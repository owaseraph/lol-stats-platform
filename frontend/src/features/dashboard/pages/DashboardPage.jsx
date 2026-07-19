import { useEffect, useState, useCallback } from 'react';
import { useAuth } from '../../../context/AuthContext';
import { compareStats } from '../../../api/stats';
import { syncRiotAccount } from '../../../api/riot';
import LinkAccountForm from '../components/LinkAccountForm';
import RankCard from '../components/RankCard';
import MatchRow from '../components/MatchRow';

export default function DashboardPage() {
  const { user } = useAuth();

  const [account, setAccount] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [hasLinkedAccount, setHasLinkedAccount] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [error, setError] = useState('');

  const loadStats = useCallback(async () => {
    setError('');
    try {
      const data = await compareStats(user.id);
      setAccount(data.me);
      setHasLinkedAccount(true);
    } catch (err) {
      if (err.response && err.response.status === 404) {
        setHasLinkedAccount(false);
      } else {
        setError('Could not load your stats. Please try again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [user.id]);

  useEffect(() => {
    loadStats();
  }, [loadStats]);

  async function handleRefresh() {
    if (!account) return;
    setIsRefreshing(true);
    setError('');
    try {
      await syncRiotAccount({
        gameName: account.game_name,
        tagLine: account.tag_line,
        region: account.region,
        platform: account.platform,
        matchCount: 20,
      });
      await loadStats();
    } catch {
      setError('Refresh failed - please try again in a moment.');
    } finally {
      setIsRefreshing(false);
    }
  }

  if (isLoading) {
    return <p>Loading your dashboard...</p>;
  }

  if (!hasLinkedAccount) {
    return <LinkAccountForm onLinked={loadStats} />;
  }

  return (
    <div>
      <div className="panel-header">
        <h1 style={{ margin: 0 }}>{account.game_name}<span style={{ color: 'var(--color-text-dim)' }}>#{account.tag_line}</span></h1>
        <button className="btn" onClick={handleRefresh} disabled={isRefreshing}>
          {isRefreshing ? 'Refreshing...' : 'Refresh stats'}
        </button>
      </div>

      {error && <p className="form-error" role="alert">{error}</p>}

      <section className="panel">
        <h2>Ranked</h2>
        {account.ranks.length === 0 ? (
          <p className="list-empty">Unranked in all queues.</p>
        ) : (
          account.ranks.map((rank) => <RankCard key={rank.queue_type} rank={rank} />)
        )}
      </section>

      <section className="panel">
        <h2>Recent matches · {account.win_rate}% WR</h2>
        {account.recent_matches.map((match) => (
          <MatchRow key={match.match_id} match={match} />
        ))}
      </section>
    </div>
  );
}