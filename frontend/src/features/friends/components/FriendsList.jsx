import { Link } from 'react-router-dom';
import { useAuth } from '../../../context/AuthContext';

function getOtherUser(friendship, currentUserId) {
  return friendship.from_user.id === currentUserId ? friendship.to_user : friendship.from_user;
}

export default function FriendsList({ friendships }) {
  const { user } = useAuth();

  return (
    <section className="panel">
      <h2>Your friends</h2>

      {friendships.length === 0 ? (
        <p className="list-empty">No friends yet - search for someone above to send a request.</p>
      ) : (
        <ul>
          {friendships.map((friendship) => {
            const friend = getOtherUser(friendship, user.id);
            return (
              <li key={friendship.id} className="list-row">
                <span>{friend.display_name || friend.username}</span>
                <Link to={`/compare?userId=${friend.id}`} className="btn btn-sm">Compare stats</Link>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}