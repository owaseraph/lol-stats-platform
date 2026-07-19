import RankCard from '../../dashboard/components/RankCard';
import MatchRow from '../../dashboard/components/MatchRow';

export default function ComparisonColumn({ label, account }) {
  return (
    <div>
      <h2>{label} · {account.game_name}#{account.tag_line}</h2>

      <section className="panel">
        {account.ranks.length === 0 ? (
          <p className="list-empty">Unranked</p>
        ) : (
          account.ranks.map((rank) => <RankCard key={rank.queue_type} rank={rank} />)
        )}
      </section>

      <section className="panel">
        <p style={{ color: 'var(--color-teal)', fontFamily: 'var(--font-mono)' }}>
          {account.win_rate}% WR · last {account.recent_matches.length}
        </p>
        {account.recent_matches.map((match) => (
          <MatchRow key={match.match_id} match={match} />
        ))}
      </section>
    </div>
  );
}