const QUEUE_LABELS = {
  RANKED_SOLO_5x5: 'Solo/Duo',
  RANKED_FLEX_SR: 'Flex',
};

// Real League tier colors - drives the gem badge and its glow.
const TIER_COLORS = {
  IRON: '#5b5a56',
  BRONZE: '#8c5a3c',
  SILVER: '#9aa4af',
  GOLD: '#c8aa6e',
  PLATINUM: '#3fa6a6',
  EMERALD: '#2e9e64',
  DIAMOND: '#576bcf',
  MASTER: '#9b4dca',
  GRANDMASTER: '#e84057',
  CHALLENGER: '#f0e6d2',
};

export default function RankCard({ rank }) {
  const games = rank.wins + rank.losses;
  const winRate = games > 0 ? Math.round((rank.wins / games) * 100) : 0;
  const tierColor = TIER_COLORS[rank.tier] || '#c8aa6e';

  return (
    <div className="rank-badge">
      <div className="rank-badge-gem" style={{ '--tier-color': tierColor }} />
      <div className="rank-badge-body">
        <div className="rank-badge-queue">{QUEUE_LABELS[rank.queue_type] || rank.queue_type}</div>
        <div className="rank-badge-tier">{rank.tier} {rank.rank}</div>
        <div className="rank-badge-record">{rank.wins}W {rank.losses}L · {winRate}%</div>
      </div>
      <div className="rank-badge-lp">{rank.league_points} LP</div>
    </div>
  );
}