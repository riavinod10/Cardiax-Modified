const INK = "#282929";
const CORAL = "#EA5F3A";
const CORAL_DARK = "#C9472A";
const SUN = "#FFCF4F";
const INDIGO = "#5C78BA";
const BLUSH = "#F7A1A8";

const BODY =
  "M120 196 C 96 186 52 156 44 118 C 36 80 60 50 90 52 C 104 53 114 62 120 72 C 126 62 136 53 150 52 C 180 50 204 80 196 118 C 188 156 144 186 120 196 Z";

const ARMS = {
  idle: { l: "M54 132 C 36 146 30 166 36 180", lh: [36, 186], r: "M186 130 C 206 114 214 92 210 72", rh: [210, 66], wave: "r" },
  happy: { l: "M54 128 C 36 112 30 90 34 70", lh: [34, 64], r: "M186 128 C 204 112 210 90 206 70", rh: [206, 64], wave: "both" },
  worried: { l: "M54 130 C 36 138 36 156 52 158", lh: [56, 156], r: "M186 130 C 204 138 204 156 188 158", rh: [184, 156] },
  dizzy: { l: "M54 130 C 34 128 22 140 14 152", lh: [12, 156], r: "M186 130 C 206 128 218 140 226 152", rh: [228, 156], wobble: true },
  thinking: { l: "M54 132 C 36 146 30 166 36 180", lh: [36, 186], r: "M186 134 C 204 156 182 170 156 158", rh: [152, 156] },
  loading: { l: "M54 130 C 36 120 26 132 22 146", lh: [20, 150], r: "M186 130 C 204 120 214 132 218 146", rh: [220, 150], wobble: true },
};

function Limb({ d }) {
  return (
    <g>
      <path d={d} fill="none" stroke={INK} strokeWidth="17" strokeLinecap="round" />
      <path d={d} fill="none" stroke={CORAL} strokeWidth="10" strokeLinecap="round" />
    </g>
  );
}

function Glove({ x, y }) {
  return (
    <g>
      <circle cx={x} cy={y} r="13" fill="#fff" stroke={INK} strokeWidth="3" />
      <path d={`M${x - 6} ${y - 4} q 3 -5 7 -1`} fill="none" stroke={INK} strokeWidth="2" strokeLinecap="round" />
    </g>
  );
}

function Eyes({ mood }) {
  if (mood === "dizzy") {
    const spiral = (cx, cy) =>
      `M${cx} ${cy} m -1 0 a 1 1 0 1 1 2 0 a 3 3 0 1 1 -6 0 a 6 6 0 1 1 12 0 a 9 9 0 1 1 -18 0`;
    return (
      <g className="hx-dizzy-eyes">
        {[[100, 112], [140, 112]].map(([x, y]) => (
          <g key={x}>
            <ellipse cx={x} cy={y} rx="13" ry="15" fill="#fff" stroke={INK} strokeWidth="3" />
            <path d={spiral(x, y)} fill="none" stroke={INK} strokeWidth="2" strokeLinecap="round" />
          </g>
        ))}
      </g>
    );
  }
  const look = { idle: [1, 1], happy: [0, 0], worried: [0, 3], thinking: [4, -4], loading: [0, -5] }[mood] || [0, 0];
  const closed = mood === "happy";
  return (
    <g className="hx-blink">
      {[[100, 112], [140, 112]].map(([x, y]) =>
        closed ? (
          <path key={x} d={`M${x - 11} ${y + 2} Q ${x} ${y - 12} ${x + 11} ${y + 2}`} fill="none" stroke={INK} strokeWidth="4" strokeLinecap="round" />
        ) : (
          <g key={x}>
            <ellipse cx={x} cy={y} rx="13" ry="16" fill="#fff" stroke={INK} strokeWidth="3" />
            <circle cx={x + look[0]} cy={y + look[1]} r="7.5" fill={INK} />
            <circle cx={x + look[0] + 2.5} cy={y + look[1] - 3} r="2.6" fill="#fff" />
          </g>
        )
      )}
    </g>
  );
}

function Brows({ mood }) {
  const b = {
    worried: ["M88 92 L 108 98", "M152 92 L 132 98"],
    thinking: ["M88 94 Q 99 88 110 94", "M130 88 Q 141 82 152 90"],
    loading: ["M88 92 Q 99 86 110 92", "M130 92 Q 141 86 152 92"],
    dizzy: ["M88 92 Q 99 98 110 92", "M130 92 Q 141 98 152 92"],
  }[mood];
  if (!b) return null;
  return b.map((d) => <path key={d} d={d} fill="none" stroke={INK} strokeWidth="3.5" strokeLinecap="round" />);
}

function Mouth({ mood }) {
  if (mood === "happy" || mood === "idle") {
    const big = mood === "happy";
    return (
      <g>
        <path d={big ? "M104 134 Q 120 158 136 134 Z" : "M108 136 Q 120 150 132 136 Z"} fill={INK} stroke={INK} strokeWidth="3" strokeLinejoin="round" />
        <ellipse cx="120" cy={big ? 146 : 143} rx={big ? 7 : 5} ry={big ? 4 : 3} fill="#F58B8B" />
      </g>
    );
  }
  if (mood === "worried") return <path d="M106 144 q 7 -7 14 0 t 14 0" fill="none" stroke={INK} strokeWidth="3.5" strokeLinecap="round" />;
  if (mood === "thinking") return <path d="M112 142 Q 122 138 130 144" fill="none" stroke={INK} strokeWidth="3.5" strokeLinecap="round" />;
  if (mood === "loading") return <ellipse cx="120" cy="142" rx="5" ry="6" fill={INK} />;
  return <path d="M106 142 q 5 -5 10 0 t 10 0 t 10 0" fill="none" stroke={INK} strokeWidth="3.5" strokeLinecap="round" />;
}

function Extras({ mood }) {
  if (mood === "worried")
    return (
      <path className="hx-sweat" d="M178 74 C 172 86 170 92 178 96 C 186 92 184 86 178 74 Z" fill="#9DC4F5" stroke={INK} strokeWidth="2.5" />
    );
  if (mood === "thinking" || mood === "loading")
    return (
      <text className="hx-q" x="198" y="46" fontFamily="'Instrument Serif', serif" fontStyle="italic" fontSize="46" fill={INDIGO} stroke={INK} strokeWidth="1.2">
        {mood === "loading" ? "…" : "?"}
      </text>
    );
  if (mood === "dizzy")
    return (
      <g className="hx-stars">
        {[[0, 0], [120, 1], [240, 2]].map(([a, i]) => (
          <path key={i} transform={`rotate(${a} 120 40) translate(120 8)`} d="M0 -8 L2.4 -2.4 L8 0 L2.4 2.4 L0 8 L-2.4 2.4 L-8 0 L-2.4 -2.4 Z" fill={SUN} stroke={INK} strokeWidth="2" />
        ))}
      </g>
    );
  if (mood === "happy")
    return (
      <g className="hx-sparkle">
        <path d="M24 44 L27 52 L35 55 L27 58 L24 66 L21 58 L13 55 L21 52 Z" fill={SUN} stroke={INK} strokeWidth="2" />
        <path d="M216 30 L218 36 L224 38 L218 40 L216 46 L214 40 L208 38 L214 36 Z" fill={SUN} stroke={INK} strokeWidth="2" />
      </g>
    );
  return null;
}

export default function Heart({ mood = "idle", size = 220, className = "", title }) {
  const arms = ARMS[mood] || ARMS.idle;
  const waveL = arms.wave === "both";
  const waveR = arms.wave === "r" || arms.wave === "both";
  return (
    <svg
      className={`heart hx-${mood} ${className}`}
      width={size}
      height={(size * 260) / 240}
      viewBox="0 0 240 260"
      role="img"
      aria-label={title || "Cardiax heart mascot"}
    >
      <defs>
        <clipPath id="hx-body-clip">
          <path d={BODY} />
        </clipPath>
      </defs>
      <ellipse className="hx-shadow" cx="120" cy="246" rx="74" ry="10" fill={INK} />
      <g className="hx-bob">
        <g className="hx-legs">
          <Limb d="M106 184 C 106 206 100 220 96 232" />
          <Limb d="M134 184 C 134 206 140 220 144 232" />
          <ellipse cx="88" cy="236" rx="17" ry="9" fill={INDIGO} stroke={INK} strokeWidth="3" />
          <ellipse cx="152" cy="236" rx="17" ry="9" fill={INDIGO} stroke={INK} strokeWidth="3" />
          <path d="M76 236 h 24 M140 236 h 24" stroke="#fff" strokeWidth="2" strokeLinecap="round" opacity="0.8" />
        </g>
        <g className={`hx-arm-l${waveL ? " hx-wave-l" : ""}${arms.wobble ? " hx-wobble" : ""}`}>
          <Limb d={arms.l} />
          <Glove x={arms.lh[0]} y={arms.lh[1]} />
        </g>
        <g className="hx-beat">
          <path d={BODY} fill={CORAL} />
          <g clipPath="url(#hx-body-clip)">
            <ellipse cx="96" cy="196" rx="92" ry="44" fill={CORAL_DARK} opacity="0.55" />
          </g>
          <path d="M168 62 C 186 70 194 92 188 116" fill="none" stroke={SUN} strokeWidth="7" strokeLinecap="round" />
          <ellipse cx="72" cy="80" rx="10" ry="5.5" transform="rotate(-38 72 80)" fill="#fff" opacity="0.85" />
          <path d={BODY} fill="none" stroke={INK} strokeWidth="4" strokeLinejoin="round" />
          <path d="M60 118 C 70 182 170 182 180 118" fill="none" stroke={INK} strokeWidth="10" strokeLinecap="round" />
          <path d="M60 118 C 70 182 170 182 180 118" fill="none" stroke={INDIGO} strokeWidth="5" strokeLinecap="round" />
          <circle cx="60" cy="116" r="4.5" fill={INK} />
          <circle cx="180" cy="116" r="4.5" fill={INK} />
          <path d="M138 166 C 142 172 146 174 150 176" fill="none" stroke={INK} strokeWidth="8" strokeLinecap="round" />
          <path d="M138 166 C 142 172 146 174 150 176" fill="none" stroke={INDIGO} strokeWidth="4" strokeLinecap="round" />
          <circle cx="153" cy="178" r="9" fill={SUN} stroke={INK} strokeWidth="3" />
          <circle cx="153" cy="178" r="3.5" fill="#fff" stroke={INK} strokeWidth="2" />
          <ellipse cx="82" cy="134" rx="9" ry="5.5" fill={BLUSH} opacity="0.8" />
          <ellipse cx="158" cy="134" rx="9" ry="5.5" fill={BLUSH} opacity="0.8" />
          <Brows mood={mood} />
          <Eyes mood={mood} />
          <Mouth mood={mood} />
        </g>
        <g className={`hx-arm-r${waveR ? " hx-wave-r" : ""}${arms.wobble ? " hx-wobble" : ""}`}>
          <Limb d={arms.r} />
          <Glove x={arms.rh[0]} y={arms.rh[1]} />
        </g>
        <Extras mood={mood} />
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
