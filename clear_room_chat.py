"""
Script to clear all messages from a 1-on-1 room (room with 2 users).
"""

from website import create_app, db
from website.models import Message, Room, ImageAchievement

app = create_app()

def clear_room_messages(room_id=None):
    """
    Clear all messages from a room.
    If room_id is None, finds all 1-on-1 rooms (rooms with exactly 2 users).
    """
    with app.app_context():
        if room_id:
            # Clear specific room
            room = Room.query.get(room_id)
            if not room:
                print(f"Room {room_id} not found!")
                return
            
            print(f"Clearing messages from room: {room.room_name} (ID: {room_id})")
            print(f"Users in room: {[u.nickname for u in room.users]}")
            
            # Get all messages in this room
            messages = Message.query.filter_by(room_id=room_id).all()
            message_ids = [msg.id for msg in messages]
            
            # Delete all achievements associated with these messages
            achievements_deleted = ImageAchievement.query.filter(ImageAchievement.message_id.in_(message_ids)).delete(synchronize_session=False)
            
            # Delete all messages
            messages_deleted = Message.query.filter_by(room_id=room_id).delete()
            
            db.session.commit()
            
            print(f"✓ Deleted {messages_deleted} messages and {achievements_deleted} achievements")
            
        else:
            # Find all 1-on-1 rooms (rooms with exactly 2 users)
            all_rooms = Room.query.all()
            one_on_one_rooms = [room for room in all_rooms if len(room.users) == 2]
            
            if not one_on_one_rooms:
                print("No 1-on-1 rooms found (rooms with exactly 2 users)")
                return
            
            print(f"Found {len(one_on_one_rooms)} 1-on-1 room(s):")
            for i, room in enumerate(one_on_one_rooms, 1):
                print(f"{i}. {room.room_name} (ID: {room.id}) - Users: {[u.nickname for u in room.users]}")
            
            # Clear all 1-on-1 rooms
            total_messages = 0
            total_achievements = 0
            
            for room in one_on_one_rooms:
                messages = Message.query.filter_by(room_id=room.id).all()
                message_ids = [msg.id for msg in messages]
                
                # Delete achievements
                achievements_deleted = ImageAchievement.query.filter(ImageAchievement.message_id.in_(message_ids)).delete(synchronize_session=False)
                
                # Delete messages
                messages_deleted = Message.query.filter_by(room_id=room.id).delete()
                
                total_messages += messages_deleted
                total_achievements += achievements_deleted
                
                print(f"✓ Cleared {messages_deleted} messages from {room.room_name}")
            
            db.session.commit()
            print(f"\n✓ Total: Deleted {total_messages} messages and {total_achievements} achievements from all 1-on-1 rooms")

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        # Clear specific room
        room_id = sys.argv[1]
        clear_room_messages(room_id)
    else:
        # Clear all 1-on-1 rooms
        print("Clearing all 1-on-1 rooms (rooms with exactly 2 users)...")
        clear_room_messages()

