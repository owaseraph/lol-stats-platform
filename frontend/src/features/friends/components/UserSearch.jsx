import { useState } from 'react';
import { searchUsers } from '../../../api/accounts';
import { sendFriendRequest } from '../../../api/friends';

export default function UserSearch({ onRequestSent }) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [sentTo, setSentTo] = useState(new Set());
  const [error, setError] = useState('');

  async function handleSearch(e) {
    e.preventDefault();
    if (!query.trim()) return;

    setIsSearching(true);
    setError('');
    try {
      const data = await searchUsers(query.trim());
      setResults(data);
    } catch {
      setError('Search failed - please try again.');
    } finally {
      setIsSearching(false);
    }
  }

  async function handleAdd(userId) {
    try {
      await sendFriendRequest(userId);
      setSentTo((prev) => new Set(prev).add(userId));
      onRequestSent?.();
    } catch (err) {
      if (err.response && err.response.data && err.response.data.non_field_errors) {
        setError(err.response.data.non_field_errors[0]);
      } else {
        setError('Could not send friend request.');
      }
    }
  }

  return (
    <section className="panel">
      <h2>Find friends</h2>
      <form className="search-bar" onSubmit={handleSearch}>
        <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search by username" />
        <button type="submit" className="btn" disabled={isSearching}>
          {isSearching ? 'Searching...' : 'Search'}
        </button>
      </form>

      {error && <p className="form-error" role="alert">{error}</p>}

      <ul>
        {results.map((u) => (
          <li key={u.id} className="list-row">
            <span>{u.display_name || u.username}</span>
            <button className="btn btn-sm" onClick={() => handleAdd(u.id)} disabled={sentTo.has(u.id)}>
              {sentTo.has(u.id) ? 'Request sent' : 'Add friend'}
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}