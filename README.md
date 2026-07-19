# Smart Note - 智能笔记应用

一个基于 Flask 的笔记管理系统，支持笔记的增删改查、标签管理、收藏功能。

## 功能

- 用户注册/登录（JWT 认证）
- 笔记管理（创建、查看、编辑、删除、搜索）
- 标签管理（创建标签、按标签筛选笔记）
- 收藏功能（收藏/取消收藏笔记）

## 技术栈

- 后端：Flask + Flask-SQLAlchemy + Flask-JWT-Extended
- 数据库：MySQL（生产）/ SQLite（测试）
- 测试：pytest

## 项目结构

- app.py - 主应用
- conftest.py - pytest 配置
- requirements.txt - 依赖
- templates/ - HTML 模板
- tests/ - 测试文件
  - test_auth.py - 认证测试
  - test_notes.py - 笔记测试
  - test_tags.py - 标签测试
  - test_favorites.py - 收藏测试

## 运行测试

安装依赖：pip install -r requirements.txt

运行测试：pytest tests/ -v

## 测试结果

20 passed

测试覆盖：
- 用户注册（正常、异常）
- 用户登录（正常、异常）
- 笔记 CRUD
- 标签管理
- 收藏功能

## 作者

苏安政 - 郑州轻工业大学 - 网络安全专业 2027 届