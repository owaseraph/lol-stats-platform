import { useState } from 'react';
import { acceptFriendRequest, rejectFriendRequest } from '../../../api/friends';

export default function PendingRequests({ requests, onChanged }) {
  const [processingId, setProcessingId] = useState(null);
  const [error, setError] = useState('');

  async function handleAccept(friendshipId) {
    setProcessingId(friendshipId);
    setError('');
    try {
      await acceptFriendRequest(friendshipId);
      onChanged();
    } catch {
      setError('Could not accept that request.');
    } finally {
      setProcessingId(null);
    }
  }

  async function handleReject(friendshipId) {
    setProcessingId(friendshipId);
    setError('');
    try {
      await rejectFriendRequest(friendshipId);
      onChanged();
    } catch {
      setError('Could not reject that request.');
    } finally {
      setProcessingId(null);
    }
  }

  return (
    <section className="panel">
      <h2>Pending requests</h2>
      {error && <p className="form-error" role="alert">{error}</p>}

      {requests.length === 0 ? (
        <p className="list-empty">No pending requests.</p>
      ) : (
        <ul>
          {requests.map((req) => (
            <li key={req.id} className="list-row">
              <span>{req.from_user.display_name || req.from_user.username}</span>
              <div style={{ display: 'flex', gap: 'var(--space-2)' }}>
                <button className="btn btn-sm" onClick={() => handleAccept(req.id)} disabled={processingId === req.id}>
                  Accept
                </button>
                <button className="btn btn-sm btn-danger" onClick={() => handleReject(req.id)} disabled={processingId === req.id}>
                  Reject
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}