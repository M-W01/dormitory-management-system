"""
费用管理模型
"""
from datetime import datetime, date
from .base import db, BaseModel


class Fee(BaseModel):
    """费用记录模型"""
    __tablename__ = 'fee'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False, index=True)
    fee_type = db.Column(db.String(20), nullable=False, index=True)  # accommodation, water, electricity, internet, other
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    due_date = db.Column(db.Date, nullable=False, index=True)
    paid_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='pending', index=True)  # pending, paid, overdue, cancelled
    payment_method = db.Column(db.String(20), nullable=True)  # cash, card, alipay, wechat, bank_transfer
    transaction_id = db.Column(db.String(100), nullable=True)
    remarks = db.Column(db.Text, nullable=True)
    period_start = db.Column(db.Date, nullable=True)  # 费用周期开始
    period_end = db.Column(db.Date, nullable=True)  # 费用周期结束

    def to_dict(self, include_details=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'student_id': self.student_id,
            'fee_type': self.fee_type,
            'fee_type_text': self.get_fee_type_text(),
            'amount': float(self.amount),
            'due_date': self.due_date.isoformat(),
            'paid_date': self.paid_date.isoformat() if self.paid_date else None,
            'status': self.status,
            'status_text': self.get_status_text(),
            'payment_method': self.payment_method,
            'payment_method_text': self.get_payment_method_text(),
            'transaction_id': self.transaction_id,
            'remarks': self.remarks,
            'period_start': self.period_start.isoformat() if self.period_start else None,
            'period_end': self.period_end.isoformat() if self.period_end else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

        if include_details:
            data['student'] = self.student.to_dict() if self.student else None
            data['days_overdue'] = self.days_overdue

        return data

    def get_fee_type_text(self):
        """获取费用类型文本"""
        type_map = {
            'accommodation': '住宿费',
            'water': '水费',
            'electricity': '电费',
            'internet': '网络费',
            'deposit': '押金',
            'fine': '罚款',
            'other': '其他'
        }
        return type_map.get(self.fee_type, '未知')

    def get_status_text(self):
        """获取状态文本"""
        status_map = {
            'pending': '待缴费',
            'paid': '已缴费',
            'overdue': '已逾期',
            'cancelled': '已取消'
        }
        return status_map.get(self.status, '未知')

    def get_payment_method_text(self):
        """获取支付方式文本"""
        method_map = {
            'cash': '现金',
            'card': '银行卡',
            'alipay': '支付宝',
            'wechat': '微信支付',
            'bank_transfer': '银行转账'
        }
        return method_map.get(self.payment_method, '未知')

    @property
    def days_overdue(self):
        """计算逾期天数"""
        if self.status == 'paid':
            return 0
        if self.due_date >= date.today():
            return 0
        return (date.today() - self.due_date).days

    def check_overdue(self):
        """检查是否逾期"""
        if self.status == 'pending' and self.due_date < date.today():
            self.status = 'overdue'
            self.save()

    def pay(self, payment_method='cash', transaction_id=None):
        """缴费"""
        if self.status == 'paid':
            raise ValueError('该费用已缴纳')

        self.status = 'paid'
        self.paid_date = date.today()
        self.payment_method = payment_method
        if transaction_id:
            self.transaction_id = transaction_id
        self.save()

    def cancel(self):
        """取消费用"""
        if self.status == 'paid':
            raise ValueError('已缴纳的费用不能取消')
        self.status = 'cancelled'
        self.save()

    @staticmethod
    def get_statistics():
        """获取费用统计"""
        from sqlalchemy import func

        stats = {
            'total_pending': Fee.query.filter(Fee.status == 'pending').count(),
            'total_overdue': Fee.query.filter(Fee.status == 'overdue').count(),
            'total_paid': Fee.query.filter(Fee.status == 'paid').count(),
            'amount_pending': float(db.session.query(func.sum(Fee.amount)).filter(Fee.status == 'pending').scalar() or 0),
            'amount_overdue': float(db.session.query(func.sum(Fee.amount)).filter(Fee.status == 'overdue').scalar() or 0),
            'amount_paid_month': float(db.session.query(func.sum(Fee.amount)).filter(
                Fee.status == 'paid',
                Fee.paid_date >= date.today().replace(day=1)
            ).scalar() or 0)
        }

        return stats

    def __repr__(self):
        return f'<Fee {self.student.name if self.student else "Unknown"} - {self.fee_type} - {self.amount}>'
