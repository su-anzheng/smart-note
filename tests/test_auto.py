class TestRegister:
    """注册接口测试"""

    def test_register_success(self, client):
        """正常注册：提供用户名和密码，应该返回 code=200"""
        response = client.post('/register', json={
            'username': 'newuser',
            'password': 'password123'
        })
        data = response.get_json()
        assert response.status_code == 200
        assert data['code'] == 200
        assert data['msg'] == '注册成功'

    def test_register_missing_username(self, client):
        response=client.post('/register',json={
            'password':'password123'
        })
        data=response.get_json()
        assert data['code']==400
        assert '不能为空' in data['msg']

    def test_register_duplicate_username(self, client):

        response = client.post('/register', json={
            'username': 'newuser',
            'password': 'password123'
        })
        response = client.post('/register', json={
            'username': 'newuser',
            'password': 'password123'
        })
        data = response.get_json()
        assert data['code'] == 400
        assert '已存在' in data['msg']
class TestLogin:
    """登录接口测试"""

    def test_login_success(self, client):
        """正常登录"""
        # 先注册一个用户
        client.post('/register', json={
            'username': 'newuser',
            'password': 'password123'
        })

        # 再用正确的用户名密码登录
        response = client.post('/login', json={
            'username': 'newuser',
            'password': 'password123'
        })
        data = response.get_json()
        assert data['code'] == 200
        assert data['msg'] == '登录成功'
        assert 'token' in data
        assert len(data['token']) > 0

    def test_login_wrong_password(self, client):
        """异常：密码错误，应该返回 code=400"""
        # 先注册
        # 再用错误的密码登录
        # 应该返回 code=400，消息包含"密码错误"
        client.post('/register', json={
            'username': 'newuser',
            'password': 'password123'
        })
        response = client.post('/login', json={
            'username': 'newuser',
            'password': 'password1234'
        })
        data = response.get_json()
        assert data['code'] == 400
        assert '密码错误' in data['msg']

    def test_login_user_not_exist(self, client):
        """用户名不存在"""
        client.post('/register', json={
            'username': 'newuser',
            'password': 'password123'
        })
        response = client.post('/login', json={
            'username': 'olduser',
            'password': 'password1234'
        })
        data = response.get_json()
        assert data['code'] == 400
        assert '用户不存在' in data['msg']

    def test_login_missing_username(self, client):
        """不传用户名"""
        client.post('/register', json={
            'username': 'newuser',
            'password': 'password123'
        })
        response = client.post('/login', json={
            'password': 'password1234'
        })
        data = response.get_json()
        assert data['code'] == 400
        assert '用户名和密码不能为空' in data['msg']

    def test_login_missing_password(self, client):
        """不传密码"""
        client.post('/register', json={
            'username': 'newuser',
            'password': 'password123'
        })
        response = client.post('/login', json={
            'username': 'newuser',
        })
        data = response.get_json()
        assert data['code'] == 400
        assert '密码不能为空' in data['msg']


