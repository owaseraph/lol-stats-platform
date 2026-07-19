import { useEffect, useState } from 'react';
import { getFriends } from '../../../api/friends';
import { useAuth } from '../../../context/AuthContext';

function getOtherUser(friendship, currentUserId) {
  return friendship.from_user.id === currentUserId ? friendship.to_user : friendship.from_user;
}

export default function FriendPicker({ onSelect }) {
  const { user } = useAuth();
  const [friends, setFriends] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    getFriends()
      .then((data) => setFriends(data.map((f) => getOtherUser(f, user.id))))
      .finally(() => setIsLoading(false));
  }, [user.id]);

  if (isLoading) return <p>Loading friends...</p>;

  return (
    <div className="panel panel-narrow">
      <h2>Compare stats with...</h2>
      {friends.length === 0 ? (
        <p className="list-empty">You don't have any friends yet - add one from the Friends page first.</p>
      ) : (
        <ul>
          {friends.map((friend) => (
            <li key={friend.id} className="list-row">
              <span>{friend.display_name || friend.username}</span>
              <button className="btn btn-sm" onClick={() => onSelect(friend.id)}>Select</button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}