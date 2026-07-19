class TestNotes:
    def test_create_note(self, auth_client):
        """正常创建笔记"""
        response = auth_client.post('/notes', json={
            'title': '测试笔记',
            'content': '这是测试内容'
        })
        data = response.get_json()
        assert data['code'] == 200
        assert data['data']['title'] == '测试笔记'

    def test_create_note_missing_title(self, auth_client):
        """不传标题"""
        response = auth_client.post('/notes', json={
            'content': '这是测试内容'
        })
        data = response.get_json()
        assert data['code'] == 400
        assert '标题不能为空' in data['msg']

    def test_get_notes(self, auth_client, sample_note):
        """获取笔记列表"""
        response = auth_client.get('/notes')
        data = response.get_json()
        assert data['code'] == 200
        assert len(data['data']) >= 1

    def test_get_note_by_id(self, auth_client, sample_note):
        """根据ID获取笔记"""
        response=auth_client.get(f'/notes/{sample_note["id"]}')
        data = response.get_json()
        assert data['code'] == 200
        assert data['data']['title'] == '测试笔记标题'

    def test_update_note(self, auth_client, sample_note):
        """更新笔记"""
        response=auth_client.put(f'/notes/{sample_note["id"]}', json={
            'title': '新标题',
            'content': '新内容'
        })
        data = response.get_json()
        assert data['code'] == 200
        # 验证内容真的变了
        response = auth_client.get(f'/notes/{sample_note["id"]}')
        data = response.get_json()
        assert data['data']['title'] == '新标题'
        assert data['data']['content'] == '新内容'


    def test_delete_note(self, auth_client, sample_note):
        """删除笔记"""
        response = auth_client.delete(f'/notes/{sample_note["id"]}')
        data = response.get_json()
        assert data['code'] == 200

        # 验证笔记没了
        response = auth_client.get(f'/notes/{sample_note["id"]}')
        data = response.get_json()
        assert data['code'] == 404





