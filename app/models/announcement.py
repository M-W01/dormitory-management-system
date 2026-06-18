"""
公告通知模型
"""
from datetime import datetime
from .base import db, BaseModel


class Announcement(BaseModel):
    """公告通知模型"""
    __tablename__ = 'announcement'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(20), default='general')  # general, important, emergency, notice
    priority = db.Column(db.String(20), default='medium')  # low, medium, high, urgent
    target_audience = db.Column(db.String(20), default='all')  # all, students, staff
    created_by = db.Column(db.String(100), nullable=False)
    published_at = db.Column(db.DateTime, nullable=True, index=True)
    expires_at = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='draft', index=True)  # draft, published, archived, cancelled
    view_count = db.Column(db.Integer, default=0, nullable=False)
    is_top = db.Column(db.Boolean, default=False, nullable=False)  # 是否置顶

    def to_dict(self, include_content=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'title': self.title,
            'type': self.type,
            'type_text': self.get_type_text(),
            'priority': self.priority,
            'priority_text': self.get_priority_text(),
            'target_audience': self.target_audience,
            'target_audience_text': self.get_target_audience_text(),
            'created_by': self.created_by,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'status': self.status,
            'status_text': self.get_status_text(),
            'view_count': self.view_count,
            'is_top': self.is_top,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_content:
            data['content'] = self.content

        return data

    def get_type_text(self):
        """获取类型文本"""
        type_map = {
            'general': '普通公告',
            'important': '重要通知',
            'emergency': '紧急通知',
            'notice': '系统通知'
        }
        return type_map.get(self.type, '未知')

    def get_priority_text(self):
        """获取优先级文本"""
        priority_map = {
            'low': '低',
            'medium': '中',
            'high': '高',
            'urgent': '紧急'
        }
        return priority_map.get(self.priority, '未知')

    def get_target_audience_text(self):
        """获取目标受众文本"""
        audience_map = {
            'all': '全体成员',
            'students': '学生',
            'staff': '教职工'
        }
        return audience_map.get(self.target_audience, '未知')

    def get_status_text(self):
        """获取状态文本"""
        status_map = {
            'draft': '草稿',
            'published': '已发布',
            'archived': '已归档',
            'cancelled': '已取消'
        }
        return status_map.get(self.status, '未知')

    def publish(self):
        """发布公告"""
        self.status = 'published'
        self.published_at = datetime.utcnow()
        self.save()

    def archive(self):
        """归档公告"""
        self.status = 'archived'
        self.save()

    def increment_view(self):
        """增加浏览次数"""
        self.view_count += 1
        self.save()

    @staticmethod
    def get_active_announcements(limit=None):
        """获取有效公告列表"""
        query = Announcement.query.filter(
            Announcement.status == 'published'
        ).filter(
            (Announcement.expires_at.is_(None)) | (Announcement.expires_at > datetime.utcnow())
        ).order_by(Announcement.is_top.desc(), Announcement.published_at.desc())

        if limit:
            query = query.limit(limit)

        return query.all()

    def __repr__(self):
        return f'<Announcement {self.title}>'
