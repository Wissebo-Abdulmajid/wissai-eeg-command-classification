const bars = [34, 52, 46, 70, 58, 78, 64, 82, 48, 67, 55, 73, 44, 61, 39, 57];

export function RuntimeSignal() {
  return (
    <div className="runtimeSignal" aria-label="Abstract runtime signal visualization">
      <div className="signalHeader">
        <span>Replay runtime</span>
        <strong>public-safe</strong>
      </div>
      <div className="signalBars" aria-hidden="true">
        {bars.map((height, index) => (
          <span key={`${height}-${index}`} style={{ height: `${height}%` }} />
        ))}
      </div>
      <div className="signalFooter">
        <span>stream</span>
        <span>buffer</span>
        <span>events</span>
      </div>
    </div>
  );
}
