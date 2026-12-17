const INK = "#282929";
const CORAL = "#EA5F3A";
const CORAL_DARK = "#C9472A";
const SUN = "#FFCF4F";

const BODY =
  "M120 196 C 96 186 52 156 44 118 C 36 80 60 50 90 52 C 104 53 114 62 120 72 C 126 62 136 53 150 52 C 180 50 204 80 196 118 C 188 156 144 186 120 196 Z";

const PULSE = "M56 140 H84 L96 118 L110 162 L124 106 L136 140 H184";

function Eyes({ mood }) {
  if (mood === "happy") {
    return (
      <g fill="none" stroke={INK} strokeWidth="5" strokeLinecap="round">
        <path d="M88 104 q 8 -9 16 0" />
        <path d="M136 104 q 8 -9 16 0" />
      </g>
    );
  }
  if (mood === "dizzy") {
    return (
      <g stroke={INK} strokeWidth="5" strokeLinecap="round">
        <path d="M89 101 h 14" />
        <path d="M137 101 h 14" />
      </g>
    );
  }
  if (mood === "thinking") {
    return (
      <g>
        <ellipse cx="96" cy="101" rx="5" ry="7" fill={INK} />
        <path d="M137 101 h 14" stroke={INK} strokeWidth="5" strokeLinecap="round" />
      </g>
    );
  }
  return (
    <g>
      {mood === "worried" && (
        <g stroke={INK} strokeWidth="4" strokeLinecap="round">
          <path d="M86 90 l 16 -5" />
          <path d="M154 90 l -16 -5" />
        </g>
      )}
      <g className="hx-blink">
        <ellipse cx="96" cy="102" rx="5" ry="7" fill={INK} />
        <ellipse cx="144" cy="102" rx="5" ry="7" fill={INK} />
      </g>
    </g>
  );
}

export default function Heart({ mood = "idle", size = 200, className = "", title }) {
  return (
    <svg
      className={`heart hx-${mood} ${className}`}
      width={size}
      height={(size * 220) / 240}
      viewBox="0 20 240 220"
      role="img"
      aria-label={title || "Cardiax mascot"}
    >
      <defs>
        <clipPath id="hx-body-clip">
          <path d={BODY} />
        </clipPath>
      </defs>
      <ellipse className="hx-shadow" cx="120" cy="222" rx="56" ry="7" fill={INK} opacity="0.18" />
      <g className="hx-bob">
        <g className="hx-beat">
          <path d={BODY} fill={CORAL} />
          <g clipPath="url(#hx-body-clip)">
            <ellipse cx="150" cy="200" rx="100" ry="46" fill={CORAL_DARK} opacity="0.45" />
          </g>
          <path d="M66 86 C 70 74 80 66 92 64" fill="none" stroke="#fff" strokeWidth="6" strokeLinecap="round" opacity="0.7" />
          <path d={BODY} fill="none" stroke={INK} strokeWidth="4" strokeLinejoin="round" />
          <Eyes mood={mood} />
          <path className="hx-pulse" d={PULSE} fill="none" stroke={INK} strokeWidth="9" strokeLinecap="round" strokeLinejoin="round" />
          <path className="hx-pulse" d={PULSE} fill="none" stroke={mood === "worried" ? SUN : "#fff"} strokeWidth="4.5" strokeLinecap="round" strokeLinejoin="round" />
        </g>
      </g>
    </svg>
  );
}

export function LogoMark({ size = 34 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" aria-hidden="true">
      <circle cx="24" cy="24" r="22" fill={SUN} stroke={INK} strokeWidth="3" />
      <path d="M24 37 C 19 35 11 29 10 22 C 9 15 14 11 19 11 C 21 11 23 13 24 15 C 25 13 27 11 29 11 C 34 11 39 15 38 22 C 37 29 29 35 24 37 Z" fill={CORAL} stroke={INK} strokeWidth="2.5" />
      <path d="M12 24 h 6 l 3 -6 l 4 11 l 3 -5 h 8" fill="none" stroke="#fff" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
