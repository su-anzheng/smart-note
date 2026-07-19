class TestFavorites:
    def test_add_favorite(self, auth_client, sample_note):
        """添加收藏"""
        response = auth_client.post(f'/notes/{sample_note["id"]}/favorite')
        data = response.get_json()
        assert data['code'] == 200


    def test_get_favorites(self, auth_client, sample_note):
        """获取收藏列表"""
        # 先添加收藏
        auth_client.post(f'/notes/{sample_note["id"]}/favorite')
        # 获取收藏列表
        response = auth_client.get('/favorites')
        data = response.get_json()
        assert data['code'] == 200
        assert len(data['data']) >= 1

    def test_remove_favorite(self, auth_client, sample_note):
        """取消收藏"""
        # 先添加收藏
        auth_client.post(f'/notes/{sample_note["id"]}/favorite')
        # 取消收藏
        response = auth_client.delete(f'/notes/{sample_note["id"]}/favorite')
        data = response.get_json()
        assert data['code'] == 200
