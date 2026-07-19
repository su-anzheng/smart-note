import pytest

import os

os.environ['TEST_ENV'] = '1'
from app import app, db

@pytest.fixture(autouse=True)
def setup_database():
    # 测试前：创建数据库表
    with app.app_context():
        db.create_all()

    yield  # 测试在这里运行

    # 测试后：清理数据库
    with app.app_context():
        db.session.remove()
        db.drop_all()
@pytest.fixture
def client():
    return app.test_client()


@pytest.fixture
def auth_client():
    # 1. 创建独立的测试客户端
    auth_client = app.test_client()

    # 2. 注册测试用户
    auth_client.post('/register', json={
        'username': 'testuser',
        'password': 'test123456'
    })

    # 3. 登录获取 token
    response = auth_client.post('/login', json={
        'username': 'testuser',
        'password': 'test123456'
    })
    token = response.get_json()['token']

    # 4. 设置认证头
    auth_client.environ_base['HTTP_AUTHORIZATION'] = f'Bearer {token}'

    return auth_client


@pytest.fixture
def sample_note(auth_client):
    response = auth_client.post('/notes', json={
        'title': '测试笔记标题',
        'content': '这是测试笔记的内容'
    })
    return response.get_json()['data']

@pytest.fixture
def sample_tag(auth_client):
    response = auth_client.post('/tags', json={
        'name': '测试标签'
    })
    return response.get_json()['data']