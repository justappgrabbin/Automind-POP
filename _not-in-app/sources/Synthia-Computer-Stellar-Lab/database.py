import os
import json
from datetime import datetime, timedelta
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.dialects.postgresql import JSON
import streamlit as st

Base = declarative_base()


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    registration_date = Column(DateTime, default=datetime.utcnow)
    birth_date = Column(String(20))
    birth_time = Column(String(20))
    birth_city = Column(String(100))
    birth_country = Column(String(100))
    display_name = Column(String(100))
    bio = Column(Text)
    preferences = Column(JSON)

    # Relationships
    consciousness_entries = relationship("ConsciousnessEntry",
                                         back_populates="user",
                                         cascade="all, delete-orphan")
    shadow_insights = relationship("ShadowInsight",
                                   back_populates="user",
                                   cascade="all, delete-orphan")
    body_interactions = relationship("BodyInteraction",
                                     back_populates="user",
                                     cascade="all, delete-orphan")
    field_friend_interactions = relationship("FieldFriendInteraction",
                                             back_populates="user",
                                             cascade="all, delete-orphan")
    council_sessions = relationship("CouncilSession",
                                    back_populates="user",
                                    cascade="all, delete-orphan")
    file_uploads = relationship("FileUpload",
                                back_populates="user",
                                cascade="all, delete-orphan")
    wisdom_texts = relationship("WisdomText",
                                back_populates="user",
                                cascade="all, delete-orphan")


class ConsciousnessEntry(Base):
    __tablename__ = 'consciousness_entries'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    resonance = Column(Float)
    integration = Column(Float)
    distortion = Column(Float)
    inversion = Column(Float)
    notes = Column(Text)

    user = relationship("User", back_populates="consciousness_entries")


class ShadowInsight(Base):
    __tablename__ = 'shadow_insights'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    archetype = Column(String(100))
    message = Column(Text)
    practice = Column(Text)
    hidden_gift = Column(Text)

    user = relationship("User", back_populates="shadow_insights")


class BodyInteraction(Base):
    __tablename__ = 'body_interactions'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    body_name = Column(String(100))
    user_message = Column(Text)
    ai_response = Column(Text)

    user = relationship("User", back_populates="body_interactions")


class FieldFriendInteraction(Base):
    __tablename__ = 'field_friend_interactions'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    friend_name = Column(String(100))
    user_message = Column(Text)
    friend_response = Column(Text)

    user = relationship("User", back_populates="field_friend_interactions")


class CouncilSession(Base):
    __tablename__ = 'council_sessions'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    council_members = Column(JSON)
    message = Column(Text)
    guidance = Column(Text)
    action_steps = Column(JSON)

    user = relationship("User", back_populates="council_sessions")


class FileUpload(Base):
    __tablename__ = 'file_uploads'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    zip_filename = Column(String(255))
    files_processed = Column(Integer)
    files_data = Column(JSON)

    user = relationship("User", back_populates="file_uploads")


class WisdomText(Base):
    __tablename__ = 'wisdom_texts'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    text_id = Column(String(100), unique=True)
    title = Column(String(255))
    author = Column(String(255))
    category = Column(String(100))
    summary = Column(Text)
    content = Column(Text)
    upload_date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="wisdom_texts")


class DatabaseManager:

    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL')
        self.engine = None
        self.SessionLocal = None
        
        if not self.database_url:
            print("Database URL not found. Using JSON fallback storage.")
            return

        try:
            # Add connection pool settings to handle SSL issues
            self.engine = create_engine(self.database_url,
                                        pool_pre_ping=True,
                                        pool_recycle=300,
                                        connect_args={"sslmode": "prefer"})
            self.SessionLocal = sessionmaker(autocommit=False,
                                             autoflush=False,
                                             bind=self.engine)
            self.init_database()
            print("Database connected successfully")
        except Exception as e:
            print(f"Database connection failed: {str(e)}. Using JSON fallback storage.")
            self.engine = None
            self.SessionLocal = None

    def init_database(self):
        """Initialize database tables"""
        try:
            Base.metadata.create_all(bind=self.engine)
        except Exception as e:
            print(f"Database initialization failed: {str(e)}")
            raise

    def get_session(self):
        """Get database session"""
        if not self.SessionLocal:
            return None
        return self.SessionLocal()

    def create_user(self, username, password_hash, birth_info=None):
        """Create a new user"""
        session = self.get_session()
        if not session:
            return False

        try:
            user = User(
                username=username,
                password_hash=password_hash,
                birth_date=birth_info.get('date') if birth_info else None,
                birth_time=birth_info.get('time') if birth_info else None,
                birth_city=birth_info.get('city') if birth_info else None,
                birth_country=birth_info.get('country')
                if birth_info else None,
                preferences={
                    'notifications': True,
                    'advanced_mode': False
                })
            session.add(user)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            return False
        finally:
            session.close()

    def get_user_by_username(self, username):
        """Get user by username"""
        session = self.get_session()
        if not session:
            return None

        try:
            user = session.query(User).filter(
                User.username == username).first()
            return user
        finally:
            session.close()

    def authenticate_user(self, username, password_hash):
        """Authenticate user"""
        session = self.get_session()
        if not session:
            return False

        try:
            user = session.query(User).filter(
                User.username == username,
                User.password_hash == password_hash).first()
            return user is not None
        finally:
            session.close()

    def update_user_profile(self, username, updates):
        """Update user profile"""
        session = self.get_session()
        if not session:
            return False

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                for key, value in updates.items():
                    if hasattr(user, key):
                        setattr(user, key, value)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            return False
        finally:
            session.close()

    def save_consciousness_metrics(self, username, metrics):
        """Save consciousness metrics"""
        session = self.get_session()
        if not session:
            return False

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                entry = ConsciousnessEntry(
                    user_id=user.id,
                    resonance=metrics.get('resonance'),
                    integration=metrics.get('integration'),
                    distortion=metrics.get('distortion'),
                    inversion=metrics.get('inversion'),
                    notes=metrics.get('notes', ''))
                session.add(entry)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            return False
        finally:
            session.close()

    def get_consciousness_entries(self, username, limit=100):
        """Get consciousness entries for user"""
        session = self.get_session()
        if not session:
            return []

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                entries = session.query(ConsciousnessEntry).filter(
                    ConsciousnessEntry.user_id == user.id).order_by(
                        ConsciousnessEntry.timestamp.desc()).limit(
                            limit).all()

                return [{
                    'timestamp': entry.timestamp.isoformat(),
                    'resonance': entry.resonance,
                    'integration': entry.integration,
                    'distortion': entry.distortion,
                    'inversion': entry.inversion,
                    'notes': entry.notes
                } for entry in entries]
            return []
        finally:
            session.close()

    def save_shadow_insight(self, username, insight):
        """Save shadow insight"""
        session = self.get_session()
        if not session:
            return False

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                shadow_insight = ShadowInsight(
                    user_id=user.id,
                    archetype=insight.get('archetype'),
                    message=insight.get('message'),
                    practice=insight.get('practice'),
                    hidden_gift=insight.get('hidden_gift'))
                session.add(shadow_insight)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            return False
        finally:
            session.close()

    def get_shadow_history(self, username, limit=50):
        """Get shadow work history"""
        session = self.get_session()
        if not session:
            return []

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                insights = session.query(ShadowInsight).filter(
                    ShadowInsight.user_id == user.id).order_by(
                        ShadowInsight.timestamp.desc()).limit(limit).all()

                return [{
                    'timestamp': insight.timestamp.isoformat(),
                    'archetype': insight.archetype,
                    'message': insight.message,
                    'practice': insight.practice,
                    'hidden_gift': insight.hidden_gift
                } for insight in insights]
            return []
        finally:
            session.close()

    def log_body_interaction(self, username, body_name, user_message,
                             ai_response):
        """Log body interaction"""
        session = self.get_session()
        if not session:
            return False

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                interaction = BodyInteraction(user_id=user.id,
                                              body_name=body_name,
                                              user_message=user_message,
                                              ai_response=ai_response)
                session.add(interaction)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            return False
        finally:
            session.close()

    def log_field_friend_interaction(self, username, friend_name, user_message,
                                     friend_response):
        """Log field friend interaction"""
        session = self.get_session()
        if not session:
            return False

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                interaction = FieldFriendInteraction(
                    user_id=user.id,
                    friend_name=friend_name,
                    user_message=user_message,
                    friend_response=friend_response)
                session.add(interaction)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            return False
        finally:
            session.close()

    def log_council_session(self, username, council_data):
        """Log council session"""
        session = self.get_session()
        if not session:
            return False

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                council_session = CouncilSession(
                    user_id=user.id,
                    council_members=council_data.get('council_members'),
                    message=council_data.get('message'),
                    guidance=council_data.get('guidance'),
                    action_steps=council_data.get('action_steps'))
                session.add(council_session)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            return False
        finally:
            session.close()

    def log_file_upload(self, username, zip_filename, extracted_files):
        """Log file upload"""
        session = self.get_session()
        if not session:
            return False

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                file_upload = FileUpload(user_id=user.id,
                                         zip_filename=zip_filename,
                                         files_processed=len(extracted_files),
                                         files_data=extracted_files)
                session.add(file_upload)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            return False
        finally:
            session.close()

    def get_file_upload_history(self, username, limit=20):
        """Get file upload history"""
        session = self.get_session()
        if not session:
            return []

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                uploads = session.query(FileUpload).filter(
                    FileUpload.user_id == user.id).order_by(
                        FileUpload.timestamp.desc()).limit(limit).all()

                return [{
                    'timestamp': upload.timestamp.isoformat(),
                    'zip_filename': upload.zip_filename,
                    'files_processed': upload.files_processed,
                    'files': upload.files_data
                } for upload in uploads]
            return []
        finally:
            session.close()

    def add_wisdom_text(self, username, text_data):
        """Add wisdom text"""
        session = self.get_session()
        if not session:
            return False

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                wisdom_text = WisdomText(user_id=user.id,
                                         text_id=text_data.get('id'),
                                         title=text_data.get('title'),
                                         author=text_data.get('author'),
                                         category=text_data.get('category'),
                                         summary=text_data.get('summary'),
                                         content=text_data.get('content'))
                session.add(wisdom_text)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            return False
        finally:
            session.close()

    def get_wisdom_texts(self, limit=100):
        """Get all wisdom texts"""
        session = self.get_session()
        if not session:
            return []

        try:
            texts = session.query(WisdomText).order_by(
                WisdomText.upload_date.desc()).limit(limit).all()

            return [{
                'id': text.text_id,
                'title': text.title,
                'author': text.author,
                'category': text.category,
                'summary': text.summary,
                'content': text.content,
                'upload_date': text.upload_date.isoformat(),
                'uploaded_by': text.user.username
            } for text in texts]
        finally:
            session.close()

    def get_user_statistics(self, username):
        """Get user statistics"""
        session = self.get_session()
        if not session:
            return {}

        try:
            user = session.query(User).filter(
                User.username == username).first()
            if user:
                # Get latest consciousness metrics
                latest_consciousness = session.query(
                    ConsciousnessEntry).filter(
                        ConsciousnessEntry.user_id == user.id).order_by(
                            ConsciousnessEntry.timestamp.desc()).first()

                consciousness_data = {}
                if latest_consciousness:
                    consciousness_data = {
                        'resonance': latest_consciousness.resonance,
                        'integration': latest_consciousness.integration,
                        'distortion': latest_consciousness.distortion,
                        'inversion': latest_consciousness.inversion,
                        'last_updated':
                        latest_consciousness.timestamp.isoformat()
                    }

                # Count interactions
                body_interactions = session.query(BodyInteraction).filter(
                    BodyInteraction.user_id == user.id).count()

                field_friend_interactions = session.query(
                    FieldFriendInteraction).filter(
                        FieldFriendInteraction.user_id == user.id).count()

                council_sessions = session.query(CouncilSession).filter(
                    CouncilSession.user_id == user.id).count()

                shadow_insights = session.query(ShadowInsight).filter(
                    ShadowInsight.user_id == user.id).count()

                return {
                    'registration_date':
                    user.registration_date.isoformat()
                    if user.registration_date else None,
                    'total_body_interactions':
                    body_interactions,
                    'total_field_friend_interactions':
                    field_friend_interactions,
                    'total_council_sessions':
                    council_sessions,
                    'total_shadow_insights':
                    shadow_insights,
                    'consciousness_metrics':
                    consciousness_data,
                    'birth_info': {
                        'date': user.birth_date,
                        'time': user.birth_time,
                        'city': user.birth_city,
                        'country': user.birth_country
                    } if user.birth_date is not None else {},
                    'preferences':
                    user.preferences or {}
                }
            return {}
        finally:
            session.close()
