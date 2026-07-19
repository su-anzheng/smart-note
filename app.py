from flask import Flask, request,jsonify,render_template
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import create_access_token, JWTManager, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta
import os
app = Flask(__name__)

# 测试时使用SQLite，正常运行时使用MySQL
if os.environ.get('TEST_ENV') == '1':
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_smart_note.db'
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:123456@localhost/smart_note'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'smart_note_secret_2026'

db = SQLAlchemy(app)
jwt = JWTManager(app)


class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=db.func.now())


note_tag = db.Table('note_tag', db.Column('note_id', db.Integer, db.ForeignKey('note.id'), primary_key=True),
                    db.Column('tag_id', db.Integer, db.ForeignKey('tag.id'), primary_Key=True))


class Tag(db.Model):
    __tablename__ = 'tag'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    def to_dict(self):
        return {
            'id':self.id,
            'title':self.title,
            'content':self.content,
            'created_at':self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'user_id':self.user_id
        }


#Favorite模型
class Favorite(db.Model):
    __tablename__='favorite'
    id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    user_id=db.Column(db.Integer,db.ForeignKey('user.id'),nullable=False)
    note_id=db.Column(db.Integer,db.ForeignKey('note.id'),nullable=False)
    created_at=db.Column(db.DateTime,default=db.func.now())


class Note(db.Model):
    __tablename__ = 'note'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text)
    tags = db.relationship('Tag', secondary=note_tag, backref='notes')
    created_at = db.Column(db.DateTime, default=db.func.now())
    updated_at = db.Column(db.DateTime, default=db.func.now(), onupdate=db.func.now())
    def to_dict(self):
        return {
            'id':self.id,
            'title':self.title,
            'content':self.content,
            'created_at':self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'user_id':self.user_id
        }

#首页路由
@app.route('/')
def index():
    return render_template('index.html')
#登录页面路由
@app.route('/login_page')
def login_page():
    return render_template('login.html')
#注册页面路由
@app.route('/register')
def register_page():
    return render_template('register.html')
#写笔记页面路由
@app.route('/create_note')
def create_note_page():
    return render_template('create_note.html')
@app.route('/edit_note/<int:note_id>')
def edit_note_page(note_id):
    return render_template('edit_note.html')


@app.route('/tags',methods=['GET'])
@jwt_required()
def get_tags():
    tags=Tag.query.all()
    return {'code':200,'data':[{'id':t.id,'name':t.name} for t in tags]}


@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')

    if not username or not password:
        return {'code': 400, 'msg': '用户名和密码不能为空'}

    if User.query.filter_by(username=username).first():
        return {'code': 400, 'msg': '用户名已存在'}

    user = User(
        username=username,
        password_hash=generate_password_hash(password),
        email=email
    )
    db.session.add(user)
    db.session.commit()

    return {'code': 200, 'msg': '注册成功'}


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return {'code': 400, 'msg': '用户名和密码不能为空'}

    user = User.query.filter_by(username=username).first()

    if not user:
        return {'code': 400, 'msg': '用户不存在'}

    if not check_password_hash(user.password_hash, password):
        return {'code': 400, 'msg': '密码错误'}

    token = create_access_token(identity=str(user.id),
    expires_delta=timedelta(hours=24))
    return {'code': 200, 'msg': '登录成功', 'token': token}


@app.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    user_id = get_jwt_identity()
    user = db.session.get(User, int(user_id))
    result = {
        'code': 200,
        'data': {
            'id': user.id,
            'username': user.username,
            'email': user.email or ''
        }
    }
    return result


@app.route('/notes', methods=['POST'])
@jwt_required()
def created_note():
    user_id = get_jwt_identity()
    data = request.get_json()
    title = data.get('title')
    content = data.get('content')

    if not title:
        return {'code': 400, 'msg': '标题不能为空'}

    note = Note(user_id=int(user_id), title=title, content=content or '')
    db.session.add(note)
    db.session.commit()

    return {
        'code': 200,
        'msg': '创建成功',
        'data': {
            'id': note.id,
            'title': note.title,
            'content': note.content
        }
    }


@app.route('/notes', methods=['GET'])
@jwt_required()
def get_notes():
    user_id = get_jwt_identity()
    notes = Note.query.filter_by(user_id=int(user_id)).all()
    result = []
    for note in notes:
        result.append(
            {
                'id': note.id,
                'title': note.title,
                'content': note.content,
                'created_at': note.created_at.strftime('%Y-%m-%d %H:%M:%S')
            }
        )
    return {'code': 200, 'data': result}


@app.route('/notes/<int:note_id>', methods=['GET'])
@jwt_required()
def get_note(note_id):
    user_id = get_jwt_identity()
    note = db.session.get(Note, note_id)
    if not note or note.user_id != int(user_id):
        return {'code': 404, 'msg': '笔记不存在'}
    return {
        'code': 200,
        'data': {
            'id': note_id,
            'title': note.title,
            'content': note.content,
            'created_at': note.created_at.strftime('%Y-%m-%d %H:%M:%S')

        }
    }

#搜索笔记
@app.route('/notes/search',methods=['GET'])
@jwt_required()
def search_notes():
    keyword=request.args.get('keyword','')
    notes=Note.query.filter(
        Note.title.contains(keyword) | Note.content.contains(keyword)
    ).all()
    return jsonify({
        'code':200,
        'data':[note.to_dict() for note in notes]
    })




# 更新笔记
@app.route('/notes/<int:note_id>', methods=['PUT'])
@jwt_required()
def updated_note(note_id):
    user_id = get_jwt_identity()
    note = db.session.get(Note, note_id)
    if not note or note.user_id != int(user_id):
        return {'code': 404, 'msg': '笔记不存在'}
    data = request.get_json()
    title = data.get('title')
    content = data.get('content')

    if title:
        note.title = title
    if content is not None:
        note.content = content
    db.session.commit()
    return {
        'code': 200,
        'msg': '更新成功',
        'data': {
            'id': note_id,
            'title': note.title,
            'content': note.content
        }
    }


# 删除笔ji
@app.route('/notes/<int:note_id>', methods=['DELETE'])
@jwt_required()
def delete_note(note_id):
    user_id = get_jwt_identity()
    note = db.session.get(Note, note_id)
    if not note or note.user_id != int(user_id):
        return {'code': 404, 'msg': '笔记不存在'}
    # 先删除这篇笔记的所有收藏记录
    Favorite.query.filter_by(note_id=note_id).delete()
    db.session.delete(note)
    db.session.commit()

    return {'code': 200, 'msg': '删除成功'}


# 创建标签
@app.route('/tags', methods=['POST'])
@jwt_required()
def create_tag():
    data = request.get_json()
    name = data.get('name')

    if not name:
        return {'code': 400, 'msg': '标签名不能为空'}

    existing = Tag.query.filter_by(name=name).first()
    if existing:
        return {'code': 400, 'msg': '标签已存在'}

    tag = Tag(name=name)
    db.session.add(tag)
    db.session.commit()
    return {'code':200,'msg':'创建成功','data':{'id':tag.id,'name':tag.name}}


# 给笔记加标签
@app.route('/notes/<int:note_id>/tags', methods=['POST'])
@jwt_required()
def add_tag_to_note(note_id):
    user_id = get_jwt_identity()
    note = db.session.get(Note, note_id)
    if not note or note.user_id != int(user_id):
        return {'code': 404, 'msg': '笔记不存在'}
    data = request.get_json()
    tag_id = data.get('tag_id')
    tag = db.session.get(Tag, tag_id)
    if not tag:
        return {'code': 404, 'mag': '标签不存在'}
    if tag in note.tags:
        return {'code': 400, 'msg': '该标签已添加'}

    note.tags.append(tag)
    db.session.commit()
    return {'code': 200, 'msg': '添加成功'}


# 按标签查笔记
@app.route('/tags/<int:tag_id>/notes', methods=['GET'])
@jwt_required()
def get_notes_by_tag(tag_id):
    user_id = get_jwt_identity()
    tag = db.session.get(Tag, tag_id)
    if not tag:
        return {'code': 404, 'msg': '标签不存在'}
    result = []
    for note in tag.notes:
        if note.user_id == int(user_id):
            result.append({
                'id': note.id,
                'title': note.title,
                'content':note.content,
                'created_at': note.created_at.strftime('%Y-%m-%d %H:%M:%S')
            })
    return {'code': 200, 'data': result}

#收藏笔记
@app.route('/notes/<int:note_id>/favorite',methods=['POST'])
@jwt_required()
def favorite_note(note_id):
    user_id=get_jwt_identity()
    note=db.session.get(Note,note_id)
    if not note:
        return {'code':404,'msg':'笔记不存在'}
    existing=Favorite.query.filter_by(
        user_id=int(user_id),
        note_id=note_id
    ).first()
    if existing:
        return {'code':400,'msg':'已收藏过'}
    fav=Favorite(user_id=int(user_id),note_id=note_id)
    db.session.add(fav)
    db.session.commit()
    return {'code':200,'msg':'收藏成功'}

#取消收藏
@app.route('/notes/<int:note_id>/favorite',methods=['DELETE'])
@jwt_required()
def unfavorite_note(note_id):
    user_id=get_jwt_identity()
    fav=Favorite.query.filter_by(
        user_id=int(user_id),
        note_id=note_id
    ).first()
    if not fav:
        return {'code':404,'msg':'为收藏过'}
    db.session.delete(fav)
    db.session.commit()
    return {'code':200,'msg':'取消收藏成功'}

#获取收藏列表
@app.route('/favorites',methods=['GET'])
@jwt_required()
def get_favorites():
    user_id=get_jwt_identity()
    favorites=Favorite.query.filter_by(
        user_id=int(user_id)
    ).all()
    result=[]
    for fav in favorites:
        note=db.session.get(Note,fav.note_id)
        if note:
            result.append({
                'id':note.id,
                'title':note.title,
                'created_at':note.created_at.strftime('%Y-%m-%d %H:%M:%S')
            })
    return  {'code':200,'data':result}


if __name__ == '__main__':
    app.run(debug=True)
