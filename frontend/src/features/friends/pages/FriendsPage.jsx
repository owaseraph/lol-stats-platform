import { useCallback, useEffect, useState } from 'react';
import { getFriends, getPendingRequests } from '../../../api/friends';
import UserSearch from '../components/UserSearch';
import PendingRequests from '../components/PendingRequests';
import FriendsList from '../components/FriendsList';

export default function FriendsPage() {
  const [friends, setFriends] = useState([]);
  const [pendingRequests, setPendingRequests] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = useCallback(async () => {
    setError('');
    try {
      const [friendsData, requestsData] = await Promise.all([getFriends(), getPendingRequests()]);
      setFriends(friendsData);
      setPendingRequests(requestsData);
    } catch {
      setError('Could not load your friends data.');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  if (isLoading) {
    return <p>Loading friends...</p>;
  }

  return (
    <div>
      <h1>Friends</h1>
      {error && <p className="form-error" role="alert">{error}</p>}

      <UserSearch onRequestSent={loadData} />
      <PendingRequests requests={pendingRequests} onChanged={loadData} />
      <FriendsList friendships={friends} />
    </div>
  );
}