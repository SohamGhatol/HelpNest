from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from flask_socketio import emit, join_room, leave_room
from models import db, Message, User, HelpRequest
from app import socketio
from datetime import datetime

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/')
@login_required
def index():
    """Chat index page"""
    # Get all conversations
    sent_messages = Message.query.filter_by(sender_id=current_user.user_id)\
        .order_by(Message.created_at.desc()).all()
    
    received_messages = Message.query.filter_by(receiver_id=current_user.user_id)\
        .order_by(Message.created_at.desc()).all()
    
    # Get unique conversation partners
    conversation_partners = set()
    for msg in sent_messages:
        conversation_partners.add(msg.receiver_id)
    for msg in received_messages:
        conversation_partners.add(msg.sender_id)
    
    # Get user details for each partner
    conversations = []
    for partner_id in conversation_partners:
        partner = User.query.get(partner_id)
        if partner:
            # Get last message
            last_message = Message.query.filter(
                db.or_(
                    db.and_(Message.sender_id == current_user.user_id, 
                           Message.receiver_id == partner_id),
                    db.and_(Message.sender_id == partner_id, 
                           Message.receiver_id == current_user.user_id)
                )
            ).order_by(Message.created_at.desc()).first()
            
            # Count unread messages
            unread_count = Message.query.filter_by(
                sender_id=partner_id,
                receiver_id=current_user.user_id,
                is_read=False
            ).count()
            
            conversations.append({
                'partner': partner,
                'last_message': last_message,
                'unread_count': unread_count
            })
    
    # Sort by last message time
    conversations.sort(key=lambda x: x['last_message'].created_at if x['last_message'] else datetime.min, 
                      reverse=True)
    
    return render_template('chat/index.html', conversations=conversations)

@chat_bp.route('/conversation/<int:user_id>')
@login_required
def conversation(user_id):
    """View conversation with specific user"""
    partner = User.query.get_or_404(user_id)
    
    # Get all messages between current user and partner
    messages = Message.query.filter(
        db.or_(
            db.and_(Message.sender_id == current_user.user_id, 
                   Message.receiver_id == user_id),
            db.and_(Message.sender_id == user_id, 
                   Message.receiver_id == current_user.user_id)
        )
    ).order_by(Message.created_at.asc()).all()
    
    # Mark messages as read
    unread_messages = Message.query.filter_by(
        sender_id=user_id,
        receiver_id=current_user.user_id,
        is_read=False
    ).all()
    
    for msg in unread_messages:
        msg.is_read = True
    
    db.session.commit()
    
    # Get related task if any
    related_task = None
    if messages:
        task_id = messages[0].request_id
        if task_id:
            related_task = HelpRequest.query.get(task_id)
    
    return render_template('chat/conversation.html',
                         partner=partner,
                         messages=messages,
                         related_task=related_task)

@chat_bp.route('/send', methods=['POST'])
@login_required
def send_message():
    """Send a message via AJAX"""
    data = request.get_json()
    receiver_id = data.get('receiver_id')
    message_text = data.get('message')
    request_id = data.get('request_id')
    
    if not receiver_id or not message_text:
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Create message
    message = Message(
        sender_id=current_user.user_id,
        receiver_id=receiver_id,
        message_text=message_text,
        request_id=request_id
    )
    
    db.session.add(message)
    db.session.commit()
    
    # Send notification to receiver
    from utils import send_notification
    send_notification(
        receiver_id,
        'New Message',
        f'{current_user.name} sent you a message',
        'new_message'
    )
    
    return jsonify({
        'success': True,
        'message_id': message.message_id,
        'created_at': message.created_at.isoformat()
    })

@chat_bp.route('/unread-count')
@login_required
def unread_count():
    """Get unread message count"""
    count = Message.query.filter_by(
        receiver_id=current_user.user_id,
        is_read=False
    ).count()
    
    return jsonify({'count': count})

# SocketIO event handlers
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    if current_user.is_authenticated:
        join_room(f'user_{current_user.user_id}')
        emit('connected', {'user_id': current_user.user_id})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    if current_user.is_authenticated:
        leave_room(f'user_{current_user.user_id}')

@socketio.on('send_message')
def handle_send_message(data):
    """Handle real-time message sending"""
    if not current_user.is_authenticated:
        return
    
    receiver_id = data.get('receiver_id')
    message_text = data.get('message')
    request_id = data.get('request_id')
    
    if not receiver_id or not message_text:
        emit('error', {'message': 'Missing required fields'})
        return
    
    # Create message
    message = Message(
        sender_id=current_user.user_id,
        receiver_id=receiver_id,
        message_text=message_text,
        request_id=request_id
    )
    
    db.session.add(message)
    db.session.commit()
    
    # Emit to sender
    emit('message_sent', {
        'message_id': message.message_id,
        'sender_id': current_user.user_id,
        'sender_name': current_user.name,
        'message': message_text,
        'created_at': message.created_at.isoformat()
    })
    
    # Emit to receiver
    emit('new_message', {
        'message_id': message.message_id,
        'sender_id': current_user.user_id,
        'sender_name': current_user.name,
        'message': message_text,
        'created_at': message.created_at.isoformat()
    }, room=f'user_{receiver_id}')
    
    # Send notification
    from utils import send_notification
    send_notification(
        receiver_id,
        'New Message',
        f'{current_user.name} sent you a message',
        'new_message'
    )

@socketio.on('typing')
def handle_typing(data):
    """Handle typing indicator"""
    if not current_user.is_authenticated:
        return
    
    receiver_id = data.get('receiver_id')
    is_typing = data.get('is_typing', False)
    
    if receiver_id:
        emit('user_typing', {
            'user_id': current_user.user_id,
            'user_name': current_user.name,
            'is_typing': is_typing
        }, room=f'user_{receiver_id}')

@socketio.on('mark_read')
def handle_mark_read(data):
    """Mark messages as read"""
    if not current_user.is_authenticated:
        return
    
    sender_id = data.get('sender_id')
    
    if sender_id:
        messages = Message.query.filter_by(
            sender_id=sender_id,
            receiver_id=current_user.user_id,
            is_read=False
        ).all()
        
        for msg in messages:
            msg.is_read = True
        
        db.session.commit()
        
        emit('messages_read', {
            'count': len(messages)
        })
