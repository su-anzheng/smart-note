class TestTags:
    def test_create_tag(self, auth_client):
        """正常创建标签"""
        response=auth_client.post('/tags', json={'name': '测试标签'})
        data = response.get_json()
        assert data['code'] == 200
        assert data['data']['name'] == '测试标签'

    def test_create_tag_missing_name(self, auth_client):
        """不传标签名"""
        response = auth_client.post('/tags', json={})
        data = response.get_json()
        assert data['code'] == 400
        assert '标签名' in data['msg']

    def test_get_tags(self, auth_client, sample_tag):
        """获取标签列表"""
        response = auth_client.get('/tags')
        data = response.get_json()
        assert data['code'] == 200
        assert len(data['data']) >= 1
