from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import uuid
import json


def init_models(db):
    """Initialize models with database instance"""
    
    class User(UserMixin, db.Model):
        __tablename__ = 'users'
        
        id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
        email = db.Column(db.String(120), unique=True, nullable=False)
        full_name = db.Column(db.String(100), nullable=True)
        password_hash = db.Column(db.String(256), nullable=True)
        subscription_tier = db.Column(db.String(20), default='free')
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        
        # Relationship to watchlists
        watchlists = db.relationship('Watchlist', backref='user', lazy=True, cascade='all, delete-orphan')

        def __init__(self, email, password=None, full_name=None, **kwargs):
            super().__init__(**kwargs)
            self.email = email
            self.full_name = full_name or email.split('@')[0]
            if password:
                self.password_hash = generate_password_hash(password)
            self.subscription_tier = 'free'

        def check_password(self, password):
            if self.password_hash is None:
                return False
            return check_password_hash(self.password_hash, password)

        def save(self):
            try:
                db.session.add(self)
                db.session.commit()
                return self
            except Exception as e:
                db.session.rollback()
                raise e

        @staticmethod
        def get(user_id):
            return User.query.filter_by(id=user_id).first()

        @staticmethod
        def get_by_email(email):
            return User.query.filter_by(email=email).first()

        def get_id(self):
            return self.id
        
        @property
        def is_active(self):
            return True

        def __repr__(self):
            return f'<User {self.email}>'


    class Watchlist(db.Model):
        __tablename__ = 'watchlists'
        
        id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
        name = db.Column(db.String(100), nullable=False)
        user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
        watchlist_type = db.Column(db.String(20), default='normal')  # 'breakout', 'speculative', 'normal'
        stocks_json = db.Column(db.Text, default='[]')  # JSON string to store stocks data
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

        def __init__(self, name, user_id, watchlist_type='normal', **kwargs):
            super().__init__(**kwargs)
            self.name = name
            self.user_id = user_id
            self.watchlist_type = watchlist_type
            self.stocks_json = '[]'

        @property
        def stocks(self):
            """Get stocks as a list from JSON string"""
            try:
                return json.loads(self.stocks_json or '[]')
            except (json.JSONDecodeError, TypeError):
                return []

        @stocks.setter
        def stocks(self, value):
            """Set stocks as JSON string from list"""
            self.stocks_json = json.dumps(value or [])

        def add_stock(self, stock_data):
            """Add a stock to the watchlist"""
            current_stocks = self.stocks
            current_stocks.append(stock_data)
            self.stocks = current_stocks
            self.updated_at = datetime.utcnow()

        def remove_stock(self, symbol):
            """Remove a stock from the watchlist by symbol"""
            current_stocks = self.stocks
            current_stocks = [stock for stock in current_stocks if stock.get('symbol') != symbol]
            self.stocks = current_stocks
            self.updated_at = datetime.utcnow()

        def save(self):
            try:
                db.session.add(self)
                db.session.commit()
                return self
            except Exception as e:
                db.session.rollback()
                raise e

        @staticmethod
        def get(watchlist_id):
            return Watchlist.query.filter_by(id=watchlist_id).first()

        @staticmethod
        def get_by_user(user_id):
            return Watchlist.query.filter_by(user_id=user_id).all()

        @staticmethod
        def get_by_user_and_type(user_id, watchlist_type):
            return Watchlist.query.filter_by(user_id=user_id, watchlist_type=watchlist_type).all()

        def __repr__(self):
            return f'<Watchlist {self.name} ({self.watchlist_type})>'

    return User, Watchlist


# Placeholder for models - will be set by init_models()
User = None
Watchlist = None