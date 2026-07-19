import { useState } from 'react';
import { syncRiotAccount } from '../../../api/riot';

const REGIONS = ['americas', 'europe', 'asia', 'sea'];
const PLATFORMS = ['na1', 'euw1', 'eun1', 'kr', 'jp1', 'br1', 'la1', 'la2', 'oc1', 'tr1', 'ru'];

export default function LinkAccountForm({ onLinked }) {
  const [gameName, setGameName] = useState('');
  const [tagLine, setTagLine] = useState('');
  const [region, setRegion] = useState('europe');
  const [platform, setPlatform] = useState('euw1');
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setIsSubmitting(true);

    try {
      await syncRiotAccount({ gameName, tagLine, region, platform, matchCount: 20 });
      onLinked();
    } catch (err) {
      if (err.response && err.response.status === 404) {
        setError('No Riot account found with that Riot ID in that region.');
      } else if (err.response && err.response.status === 429) {
        setError('Rate limited by Riot API - wait a moment and try again.');
      } else {
        setError('Something went wrong linking that account.');
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="panel panel-narrow">
      <h2>Link your Riot account</h2>
      <form onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="gameName">Riot ID name</label>
          <input id="gameName" value={gameName} onChange={(e) => setGameName(e.target.value)} placeholder="e.g. seraph" required />
        </div>

        <div className="field">
          <label htmlFor="tagLine">Tag</label>
          <input id="tagLine" value={tagLine} onChange={(e) => setTagLine(e.target.value)} placeholder="e.g. egirl" required />
        </div>

        <div className="field">
          <label htmlFor="region">Region</label>
          <select id="region" value={region} onChange={(e) => setRegion(e.target.value)}>
            {REGIONS.map((r) => <option key={r} value={r}>{r}</option>)}
          </select>
        </div>

        <div className="field">
          <label htmlFor="platform">Platform (server)</label>
          <select id="platform" value={platform} onChange={(e) => setPlatform(e.target.value)}>
            {PLATFORMS.map((p) => <option key={p} value={p}>{p}</option>)}
          </select>
        </div>

        {error && <p className="form-error" role="alert">{error}</p>}

        <button type="submit" className="btn btn-primary" style={{ width: '100%' }} disabled={isSubmitting}>
          {isSubmitting ? 'Linking...' : 'Link account'}
        </button>
      </form>
    </div>
  );
}