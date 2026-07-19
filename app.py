import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from bson.objectid import ObjectId

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_secret_key')

# MongoDB Connection
mongo_uri = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/bookfeed')
client = MongoClient(mongo_uri)
db = client.get_default_database()

# Login Manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.username = user_data['username']

@login_manager.user_loader
def load_user(user_id):
    user_data = db.users.find_one({"_id": ObjectId(user_id)})
    if user_data:
        return User(user_data)
    return None

# Routes
@app.route('/')
def index():
    query = request.args.get('q', '')
    if query:
        # Case-insensitive search on title
        filter_query = {'title': {'$regex': query, '$options': 'i'}}
        recommendations = list(db.recommendations.find(filter_query).sort('created_at', -1))
    else:
        recommendations = list(db.recommendations.find().sort('created_at', -1))
        
    for rec in recommendations:
        rec['_id'] = str(rec['_id'])
        # Fetch comments for each recommendation
        rec['comments'] = list(db.comments.find({'recommendation_id': rec['_id']}).sort('created_at', 1))
        for comment in rec['comments']:
            comment['_id'] = str(comment['_id'])
            
    return render_template('index.html', recommendations=recommendations, search_query=query)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if db.users.find_one({"username": username}):
            flash('Username already exists')
            return redirect(url_for('register'))
        
        hashed_password = generate_password_hash(password)
        db.users.insert_one({
            "username": username,
            "password": hashed_password
        })
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user_data = db.users.find_one({"username": username})
        
        if user_data and check_password_hash(user_data['password'], password):
            user = User(user_data)
            login_user(user)
            return redirect(url_for('index'))
        
        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/post', methods=['GET', 'POST'])
@login_required
def post_recommendation():
    if request.method == 'POST':
        title = request.form.get('title')
        author = request.form.get('author')
        description = request.form.get('description')
        review = request.form.get('review')
        
        db.recommendations.insert_one({
            "user_id": current_user.id,
            "username": current_user.username,
            "title": title,
            "author": author,
            "description": description,
            "review": review,
            "created_at": datetime.utcnow()
        })
        flash('Recommendation posted!')
        return redirect(url_for('index'))
    return render_template('post.html')

@app.route('/edit_post/<post_id>', methods=['POST'])
@login_required
def edit_post(post_id):
    post = db.recommendations.find_one({"_id": ObjectId(post_id)})
    if not post or str(post['user_id']) != str(current_user.id):
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    title = request.form.get('title')
    author = request.form.get('author')
    description = request.form.get('description')
    review = request.form.get('review')

    if title and author:
        db.recommendations.update_one(
            {"_id": ObjectId(post_id)},
            {"$set": {
                "title": title,
                "author": author,
                "description": description,
                "review": review,
                "updated_at": datetime.utcnow()
            }}
        )
        return jsonify({
            'success': True,
            'post': {
                'title': title,
                'author': author,
                'description': description,
                'review': review
            }
        })
    return jsonify({'success': False, 'message': 'Missing required fields'}), 400

@app.route('/delete_post/<post_id>', methods=['POST'])
@login_required
def delete_post(post_id):
    post = db.recommendations.find_one({"_id": ObjectId(post_id)})
    if not post or str(post['user_id']) != str(current_user.id):
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    # Cascading deletion of comments
    db.comments.delete_many({"recommendation_id": post_id})
    db.recommendations.delete_one({"_id": ObjectId(post_id)})
    
    return jsonify({'success': True, 'message': 'Post deleted'})

@app.route('/comment/<rec_id>', methods=['POST'])
@login_required
def add_comment(rec_id):
    content = request.form.get('content')
    if content:
        comment_data = {
            "recommendation_id": rec_id,
            "user_id": current_user.id,
            "username": current_user.username,
            "content": content,
            "created_at": datetime.utcnow()
        }
        result = db.comments.insert_one(comment_data)
        comment_data['_id'] = str(result.inserted_id)
        comment_data['created_at'] = comment_data['created_at'].strftime('%Y-%m-%d %H:%M')
        
        return jsonify({
            'success': True, 
            'message': 'Comment posted!',
            'comment': comment_data
        })
    return jsonify({'success': False, 'message': 'Comment content is required'}), 400

@app.route('/search')
def search():
    query = request.args.get('q', '')
    if query:
        filter_query = {'title': {'$regex': query, '$options': 'i'}}
        recommendations = list(db.recommendations.find(filter_query).sort('created_at', -1))
    else:
        recommendations = list(db.recommendations.find().sort('created_at', -1))
        
    for rec in recommendations:
        rec['_id'] = str(rec['_id'])
        rec['comments'] = list(db.comments.find({'recommendation_id': rec['_id']}).sort('created_at', 1))
        for comment in rec['comments']:
            comment['_id'] = str(comment['_id'])
            
    # Return JSON for dynamic search
    return {"recommendations": recommendations, "current_user_id": current_user.id if current_user.is_authenticated else None}

@app.route('/edit_comment/<comment_id>', methods=['POST'])
@login_required
def edit_comment(comment_id):
    content = request.form.get('content')
    if not content:
        return jsonify({'success': False, 'message': 'Content is required'}), 400
        
    result = db.comments.update_one(
        {"_id": ObjectId(comment_id), "user_id": current_user.id},
        {"$set": {"content": content}}
    )
    
    if result.modified_count:
        return jsonify({'success': True, 'message': 'Comment updated!'})
    return jsonify({'success': False, 'message': 'Error updating comment or unauthorized.'}), 403

@app.route('/delete_comment/<comment_id>', methods=['POST'])
@login_required
def delete_comment(comment_id):
    result = db.comments.delete_one({"_id": ObjectId(comment_id), "user_id": current_user.id})
    if result.deleted_count:
        return jsonify({'success': True, 'message': 'Comment deleted!'})
    return jsonify({'success': False, 'message': 'Error deleting comment or unauthorized.'}), 403

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
