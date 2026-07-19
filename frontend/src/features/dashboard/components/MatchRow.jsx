export default function MatchRow({ match }) {
  const resultLabel = match.win ? 'Win' : 'Loss';
  const kda = match.deaths === 0
    ? 'Perfect'
    : ((match.kills + match.assists) / match.deaths).toFixed(2);

  const durationMinutes = Math.floor(match.game_duration / 60);
  const durationSeconds = match.game_duration % 60;

  return (
    <div className="match-row" data-result={match.win ? 'win' : 'loss'}>
      <div className="match-row-bar" />
      <div className="match-row-result">{resultLabel}</div>
      <div className="match-row-champion">{match.champion_name}</div>
      <div className="match-row-kda">{match.kills}/{match.deaths}/{match.assists} · {kda}</div>
      <div className="match-row-duration">{durationMinutes}m {durationSeconds}s</div>
    </div>
  );
}