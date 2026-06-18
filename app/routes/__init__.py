from flask import Blueprint

# 导入所有路由模块
from . import auth, admin, api, export, backup

__all__ = ['auth', 'admin', 'api', 'export', 'backup']
