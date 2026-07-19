import { useState } from 'react';
import { searchPlayer } from '../../../api/riot';
import RankCard from '../../dashboard/components/RankCard';
import MatchRow from '../../dashboard/components/MatchRow';

const REGIONS = ['americas', 'europe', 'asia', 'sea'];
const PLATFORMS = ['na1', 'euw1', 'eun1', 'kr', 'jp1', 'br1', 'la1', 'la2', 'oc1', 'tr1', 'ru'];

export default function SearchPage() {
  const [gameName, setGameName] = useState('');
  const [tagLine, setTagLine] = useState('');
  const [region, setRegion] = useState('europe');
  const [platform, setPlatform] = useState('euw1');

  const [result, setResult] = useState(null);
  const [isSearching, setIsSearching] = useState(false);
  const [error, setError] = useState('');
  const [hasSearched, setHasSearched] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setIsSearching(true);
    setHasSearched(true);

    try {
      const data = await searchPlayer({ gameName, tagLine, region, platform, matchCount: 10 });
      setResult(data);
    } catch (err) {
      setResult(null);
      if (err.response && err.response.status === 404) {
        setError('No player found with that Riot ID in that region.');
      } else if (err.response && err.response.status === 429) {
        setError('Rate limited by Riot API - wait a moment and try again.');
      } else {
        setError('Something went wrong searching for that player.');
      }
    } finally {
      setIsSearching(false);
    }
  }

  return (
    <div>
      <h1>Search a player</h1>

      <form className="panel" onSubmit={handleSubmit}>
        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr 1fr 1fr auto', gap: 'var(--space-3)', alignItems: 'end' }}>
          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="gameName">Riot ID name</label>
            <input id="gameName" value={gameName} onChange={(e) => setGameName(e.target.value)} placeholder="e.g. seraph" required />
          </div>

          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="tagLine">Tag</label>
            <input id="tagLine" value={tagLine} onChange={(e) => setTagLine(e.target.value)} placeholder="egirl" required />
          </div>

          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="region">Region</label>
            <select id="region" value={region} onChange={(e) => setRegion(e.target.value)}>
              {REGIONS.map((r) => <option key={r} value={r}>{r}</option>)}
            </select>
          </div>

          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="platform">Server</label>
            <select id="platform" value={platform} onChange={(e) => setPlatform(e.target.value)}>
              {PLATFORMS.map((p) => <option key={p} value={p}>{p}</option>)}
            </select>
          </div>

          <button type="submit" className="btn btn-primary" disabled={isSearching}>
            {isSearching ? 'Searching...' : 'Search'}
          </button>
        </div>
      </form>

      {error && <p className="form-error" role="alert">{error}</p>}

      {result && (
        <div>
          <h2>{result.game_name}<span style={{ color: 'var(--color-text-dim)' }}>#{result.tag_line}</span></h2>

          <section className="panel">
            <h2>Ranked</h2>
            {result.ranks.length === 0 ? (
              <p className="list-empty">Unranked in all queues.</p>
            ) : (
              result.ranks.map((rank) => <RankCard key={rank.queue_type} rank={rank} />)
            )}
          </section>

          <section className="panel">
            <h2>Recent matches{result.win_rate !== null ? ` · ${result.win_rate}% WR` : ''}</h2>
            {result.recent_matches.map((match) => (
              <MatchRow key={match.match_id} match={match} />
            ))}
          </section>
        </div>
      )}

      {hasSearched && !result && !error && !isSearching && (
        <p className="list-empty">No data to show.</p>
      )}
    </div>
  );
}