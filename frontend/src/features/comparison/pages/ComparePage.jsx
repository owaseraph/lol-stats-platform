import { useCallback, useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { compareStats } from '../../../api/stats';
import ComparisonColumn from '../components/ComparisonColumn';
import FriendPicker from '../components/FriendPicker';

export default function ComparePage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const userId = searchParams.get('userId');

  const [data, setData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const loadComparison = useCallback(async (targetUserId) => {
    setIsLoading(true);
    setError('');
    try {
      const result = await compareStats(targetUserId);
      setData(result);
    } catch (err) {
      if (err.response && err.response.status === 403) {
        setError("You can only compare stats with friends you're connected with.");
      } else if (err.response && err.response.status === 404) {
        setError("That user doesn't exist or has no linked Riot account.");
      } else {
        setError('Could not load comparison.');
      }
      setData(null);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    if (userId) {
      loadComparison(userId);
    } else {
      setData(null);
    }
  }, [userId, loadComparison]);

  function handleSelectFriend(selectedUserId) {
    setSearchParams({ userId: selectedUserId });
  }

  if (!userId) {
    return <FriendPicker onSelect={handleSelectFriend} />;
  }

  if (isLoading) {
    return <p>Loading comparison...</p>;
  }

  if (error) {
    return (
      <div>
        <p className="form-error" role="alert">{error}</p>
        <button className="btn" onClick={() => setSearchParams({})}>Pick a different friend</button>
      </div>
    );
  }

  if (!data) {
    return null;
  }

  return (
    <div>
      <div className="panel-header">
        <h1 style={{ margin: 0 }}>Comparison</h1>
        <button className="btn btn-sm" onClick={() => setSearchParams({})}>Compare with someone else</button>
      </div>

      <div className="compare-grid">
        <ComparisonColumn label="You" account={data.me} />
        <ComparisonColumn label="Them" account={data.them} />
      </div>
    </div>
  );
}