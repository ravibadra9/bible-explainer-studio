import React from "react";
import { TITLE_FONT } from "./fonts";

/** Crisp vector icon glyphs for GeoGlobe map pins (crown, passport, army, swords, castles, etc.). */
export const PinGlyph: React.FC<{ icon: string; size: number; stroke?: string }> = ({
  icon,
  size,
  stroke = "#111827",
}) => {
  const s = size;
  const vb = "0 0 64 64";
  switch (icon) {
    case "crown":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <path
            d="M8 46 L12 20 L24 32 L32 14 L40 32 L52 20 L56 46 Z"
            fill="#FFD426"
            stroke={stroke}
            strokeWidth="3.5"
            strokeLinejoin="round"
          />
          <rect x="10" y="46" width="44" height="8" rx="3" fill="#F59E0B" stroke={stroke} strokeWidth="3.5" />
          <circle cx="32" cy="14" r="4" fill="#FFF" stroke={stroke} strokeWidth="2.5" />
          <circle cx="12" cy="20" r="3.5" fill="#EF4444" stroke={stroke} strokeWidth="2.5" />
          <circle cx="52" cy="20" r="3.5" fill="#3B82F6" stroke={stroke} strokeWidth="2.5" />
        </svg>
      );
    case "passport":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <rect x="15" y="8" width="34" height="48" rx="4" fill="#1D4ED8" stroke="#FFFFFF" strokeWidth="3" />
          <circle cx="32" cy="29" r="10" fill="none" stroke="#FCD34D" strokeWidth="2.5" />
          <ellipse cx="32" cy="29" rx="4.5" ry="10" fill="none" stroke="#FCD34D" strokeWidth="2" />
          <line x1="22" y1="29" x2="42" y2="29" stroke="#FCD34D" strokeWidth="2" />
          <rect x="22" y="45" width="20" height="4" rx="1.5" fill="#FCD34D" />
          <rect x="24" y="13" width="16" height="3" rx="1" fill="#FCD34D" />
        </svg>
      );
    case "army":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <path
            d="M12 36 C12 20 20 12 32 12 C44 12 52 20 52 36 L55 41 L9 41 Z"
            fill="#4D7C0F"
            stroke="#FFFFFF"
            strokeWidth="3"
            strokeLinejoin="round"
          />
          <path d="M18 35 C22 25 42 25 46 35" fill="none" stroke="#A3E635" strokeWidth="2.5" opacity="0.7" />
          <path d="M19 41 L23 52 L41 52 L45 41" fill="none" stroke="#FFFFFF" strokeWidth="3" strokeLinejoin="round" />
          <polygon points="32,19 34,25 40,25 35,28 37,34 32,30 27,34 29,28 24,25 30,25" fill="#FACC15" />
        </svg>
      );
    case "castle":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <path
            d="M12 54 L12 22 L19 22 L19 28 L25 28 L25 18 L31 18 L31 24 L37 24 L37 18 L43 18 L43 28 L49 28 L49 22 L52 22 L52 54 Z"
            fill="#CBD5E1"
            stroke={stroke}
            strokeWidth="3"
            strokeLinejoin="round"
          />
          <path d="M26 54 L26 40 C26 35 38 35 38 40 L38 54 Z" fill="#334155" stroke={stroke} strokeWidth="2.5" />
          <line x1="12" y1="34" x2="52" y2="34" stroke="#64748B" strokeWidth="2" />
          <rect x="19" y="38" width="4" height="7" rx="2" fill="#1E293B" />
          <rect x="41" y="38" width="4" height="7" rx="2" fill="#1E293B" />
        </svg>
      );
    case "swords":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <g stroke={stroke} strokeWidth="2.5" strokeLinejoin="round">
            <polygon points="10,12 18,10 47,39 41,45 12,16" fill="#E2E8F0" />
            <rect x="39" y="36" width="14" height="5" rx="2" transform="rotate(-45 46 38.5)" fill="#F59E0B" />
            <line x1="45" y1="45" x2="54" y2="54" stroke="#92400E" strokeWidth="5" strokeLinecap="round" />
            <polygon points="54,12 46,10 17,39 23,45 52,16" fill="#F8FAFC" />
            <rect x="11" y="36" width="14" height="5" rx="2" transform="rotate(45 18 38.5)" fill="#F59E0B" />
            <line x1="19" y1="45" x2="10" y2="54" stroke="#92400E" strokeWidth="5" strokeLinecap="round" />
          </g>
        </svg>
      );
    case "money":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <circle cx="24" cy="36" r="14" fill="#F59E0B" stroke={stroke} strokeWidth="3" />
          <circle cx="38" cy="28" r="15" fill="#FACC15" stroke={stroke} strokeWidth="3" />
          <text x="38" y="34" textAnchor="middle" fontFamily={TITLE_FONT} fontWeight="900" fontSize="20" fill="#78350F">£</text>
          <text x="24" y="42" textAnchor="middle" fontFamily={TITLE_FONT} fontWeight="900" fontSize="16" fill="#78350F">£</text>
        </svg>
      );
    case "laws":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <rect x="14" y="10" width="36" height="44" rx="4" fill="#FEF3C7" stroke={stroke} strokeWidth="3" />
          <line x1="22" y1="22" x2="42" y2="22" stroke="#1F2937" strokeWidth="3" strokeLinecap="round" />
          <line x1="22" y1="31" x2="42" y2="31" stroke="#1F2937" strokeWidth="3" strokeLinecap="round" />
          <line x1="22" y1="40" x2="34" y2="40" stroke="#1F2937" strokeWidth="3" strokeLinecap="round" />
          <circle cx="44" cy="44" r="7" fill="#DC2626" stroke={stroke} strokeWidth="2.5" />
        </svg>
      );
    case "scales":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <line x1="32" y1="12" x2="32" y2="52" stroke="#FACC15" strokeWidth="4" strokeLinecap="round" />
          <rect x="20" y="50" width="24" height="5" rx="2" fill="#F59E0B" stroke={stroke} strokeWidth="2" />
          <line x1="12" y1="22" x2="52" y2="22" stroke="#FACC15" strokeWidth="4" strokeLinecap="round" />
          <path d="M12 22 L7 36 L17 36 Z" fill="none" stroke="#E2E8F0" strokeWidth="2" />
          <path d="M5 36 C5 42 19 42 19 36 Z" fill="#FACC15" stroke={stroke} strokeWidth="2" />
          <path d="M52 22 L47 36 L57 36 Z" fill="none" stroke="#E2E8F0" strokeWidth="2" />
          <path d="M45 36 C45 42 59 42 59 36 Z" fill="#FACC15" stroke={stroke} strokeWidth="2" />
        </svg>
      );
    case "church":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <line x1="32" y1="7" x2="32" y2="19" stroke="#FFFFFF" strokeWidth="3.5" strokeLinecap="round" />
          <line x1="27" y1="11" x2="37" y2="11" stroke="#FFFFFF" strokeWidth="3.5" strokeLinecap="round" />
          <polygon points="32,17 16,33 48,33" fill="#CBD5E1" stroke={stroke} strokeWidth="3" strokeLinejoin="round" />
          <rect x="18" y="33" width="28" height="22" fill="#F8FAFC" stroke={stroke} strokeWidth="3" />
          <path d="M27 55 L27 43 C27 39 37 39 37 43 L37 55 Z" fill="#475569" stroke={stroke} strokeWidth="2.5" />
        </svg>
      );
    case "parliament":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <polygon points="32,10 10,24 54,24" fill="#FDE68A" stroke={stroke} strokeWidth="3" strokeLinejoin="round" />
          <rect x="14" y="24" width="36" height="24" fill="#FEF3C7" stroke={stroke} strokeWidth="3" />
          <line x1="22" y1="24" x2="22" y2="48" stroke={stroke} strokeWidth="3" />
          <line x1="32" y1="24" x2="32" y2="48" stroke={stroke} strokeWidth="3" />
          <line x1="42" y1="24" x2="42" y2="48" stroke={stroke} strokeWidth="3" />
          <rect x="10" y="48" width="44" height="6" rx="2" fill="#D97706" stroke={stroke} strokeWidth="2.5" />
        </svg>
      );
    case "ballot":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <rect x="12" y="28" width="40" height="26" rx="4" fill="#3B82F6" stroke={stroke} strokeWidth="3" />
          <rect x="20" y="33" width="24" height="4" rx="2" fill="#1E3A8A" />
          <rect x="22" y="10" width="20" height="24" rx="2" fill="#FFFFFF" stroke={stroke} strokeWidth="3" />
          <path d="M26 21 L30 25 L38 16" fill="none" stroke="#16A34A" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      );
    case "explosion":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <polygon
            points="32,4 39,18 54,10 47,25 60,32 46,39 53,54 38,47 32,60 25,47 10,54 17,39 4,32 18,25 11,10 26,18"
            fill="#F97316"
            stroke="#111827"
            strokeWidth="2.5"
            strokeLinejoin="round"
          />
          <polygon
            points="32,14 37,24 47,20 42,30 50,34 40,39 44,48 34,43 32,52 29,43 20,48 24,39 14,34 22,30 17,20 27,24"
            fill="#FACC15"
          />
        </svg>
      );
    case "crowd":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <circle cx="18" cy="24" r="6.5" fill="#E2E8F0" stroke={stroke} strokeWidth="2.5" />
          <path d="M8 46 C8 36 28 36 28 46 Z" fill="#94A3B8" stroke={stroke} strokeWidth="2.5" />
          <circle cx="46" cy="24" r="6.5" fill="#E2E8F0" stroke={stroke} strokeWidth="2.5" />
          <path d="M36 46 C36 36 56 36 56 46 Z" fill="#94A3B8" stroke={stroke} strokeWidth="2.5" />
          <circle cx="32" cy="20" r="8" fill="#FFFFFF" stroke={stroke} strokeWidth="3" />
          <path d="M18 50 C18 37 46 37 46 50 Z" fill="#F8FAFC" stroke={stroke} strokeWidth="3" />
        </svg>
      );
    case "snake":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <path
            d="M14 48 C14 38 48 42 48 30 C48 20 20 24 20 15 C20 9 32 8 40 13"
            fill="none"
            stroke="#FACC15"
            strokeWidth="8"
            strokeLinecap="round"
          />
          <path
            d="M14 48 C14 38 48 42 48 30 C48 20 20 24 20 15 C20 9 32 8 40 13"
            fill="none"
            stroke={stroke}
            strokeWidth="2.2"
            strokeLinecap="round"
            opacity="0.35"
          />
          <ellipse cx="42" cy="14" rx="8" ry="6" fill="#EAB308" stroke={stroke} strokeWidth="2.5" />
          <circle cx="44" cy="12.5" r="1.8" fill="#DC2626" />
          <path d="M50 14 L57 12 M50 14 L57 17" stroke="#EF4444" strokeWidth="2.2" strokeLinecap="round" />
        </svg>
      );
    case "no_entry":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <circle cx="32" cy="32" r="22" fill="#DC2626" stroke="#FFFFFF" strokeWidth="4" />
          <rect x="17" y="28" width="30" height="8" rx="3" fill="#FFFFFF" />
        </svg>
      );
    case "football_field":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <rect x="8" y="16" width="48" height="32" rx="3" fill="#16A34A" stroke="#FFFFFF" strokeWidth="3" />
          <line x1="32" y1="16" x2="32" y2="48" stroke="#FFFFFF" strokeWidth="2.5" />
          <circle cx="32" cy="32" r="6" fill="none" stroke="#FFFFFF" strokeWidth="2.5" />
          <rect x="8" y="24" width="7" height="16" fill="none" stroke="#FFFFFF" strokeWidth="2" />
          <rect x="49" y="24" width="7" height="16" fill="none" stroke="#FFFFFF" strokeWidth="2" />
        </svg>
      );
    case "bird":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <path
            d="M12 36 C16 24 28 20 38 24 L46 14 C40 24 44 30 52 28 L42 36 C36 44 20 46 12 36 Z"
            fill="#38BDF8"
            stroke={stroke}
            strokeWidth="2.8"
            strokeLinejoin="round"
          />
          <polygon points="12,35 5,33 11,39" fill="#F59E0B" stroke={stroke} strokeWidth="2" strokeLinejoin="round" />
          <circle cx="17" cy="32" r="1.8" fill="#111827" />
        </svg>
      );
    case "lighthouse":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <polygon points="36,16 58,8 58,24" fill="#FDE047" opacity="0.65" />
          <polygon points="28,16 6,8 6,24" fill="#FDE047" opacity="0.45" />
          <rect x="26" y="10" width="12" height="10" rx="2" fill="#FEF08A" stroke={stroke} strokeWidth="2.5" />
          <polygon points="25,10 32,4 39,10" fill="#DC2626" stroke={stroke} strokeWidth="2.5" strokeLinejoin="round" />
          <polygon points="26,20 38,20 42,54 22,54" fill="#F8FAFC" stroke={stroke} strokeWidth="3" strokeLinejoin="round" />
          <polygon points="25,29 39,29 40,37 24,37" fill="#DC2626" />
          <polygon points="23,44 41,44 42,52 22,52" fill="#DC2626" />
        </svg>
      );
    case "ship":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <rect x="24" y="16" width="16" height="14" rx="2" fill="#94A3B8" stroke={stroke} strokeWidth="2.5" />
          <rect x="29" y="9" width="6" height="7" fill="#475569" stroke={stroke} strokeWidth="2" />
          <polygon points="10,32 54,32 47,48 17,48" fill="#334155" stroke="#FFFFFF" strokeWidth="2.8" strokeLinejoin="round" />
          <path d="M8 52 Q20 47 32 52 T56 52" fill="none" stroke="#38BDF8" strokeWidth="3" strokeLinecap="round" />
        </svg>
      );
    case "shield":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <path
            d="M32 8 L50 15 V30 C50 43 41 51 32 56 C23 51 14 43 14 30 V15 Z"
            fill="#10B981"
            stroke="#FFFFFF"
            strokeWidth="3.2"
            strokeLinejoin="round"
          />
          <path d="M23 32 L29 38 L42 24" fill="none" stroke="#FFFFFF" strokeWidth="4.5" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      );
    case "skull":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <path
            d="M16 28 C16 17 23 11 32 11 C41 11 48 17 48 28 C48 34 45 38 41 40 V49 H23 V40 C19 38 16 34 16 28 Z"
            fill="#F8FAFC"
            stroke={stroke}
            strokeWidth="3"
            strokeLinejoin="round"
          />
          <circle cx="25" cy="28" r="4" fill="#111827" />
          <circle cx="39" cy="28" r="4" fill="#111827" />
          <line x1="28" y1="43" x2="28" y2="49" stroke="#111827" strokeWidth="2.5" />
          <line x1="36" y1="43" x2="36" y2="49" stroke="#111827" strokeWidth="2.5" />
        </svg>
      );
    case "cross_x":
      return (
        <svg width={s} height={s} viewBox={vb}>
          <line x1="14" y1="14" x2="50" y2="50" stroke="#EF4444" strokeWidth="10" strokeLinecap="round" />
          <line x1="50" y1="14" x2="14" y2="50" stroke="#EF4444" strokeWidth="10" strokeLinecap="round" />
        </svg>
      );
    default:
      return null;
  }
};

/** Expressive Countryballs-style animated cartoon eyes for countries. */
export const PinEyes: React.FC<{ mood: "worried" | "angry" | "look_right" | "happy"; u: number; g: number }> = ({
  mood,
  u,
  g,
}) => {
  const blink = g % 75 > 71 ? 0.15 : 1;
  const px = mood === "look_right" ? 4.5 : mood === "worried" ? 3 : 0;
  const py = mood === "worried" ? -1 : 0;
  return (
    <svg width={88 * u} height={46 * u} viewBox="0 0 88 46" style={{ overflow: "visible", filter: "drop-shadow(0 3px 6px rgba(0,0,0,0.65))" }}>
      {[24, 64].map((cx, idx) => (
        <g key={cx} transform={`translate(${cx}, 24) scale(1, ${blink})`}>
          <ellipse cx="0" cy="0" rx="15" ry="17" fill="#FFFFFF" stroke="#111827" strokeWidth="3.5" />
          {mood === "happy" ? (
            <path d="M-8 2 Q0 -8 8 2" fill="none" stroke="#111827" strokeWidth="4" strokeLinecap="round" />
          ) : (
            <circle cx={px} cy={py} r="5.5" fill="#111827" />
          )}
          {mood === "worried" ? (
            <line
              x1={idx === 0 ? -12 : -10}
              y1={idx === 0 ? -16 : -22}
              x2={idx === 0 ? 10 : 12}
              y2={idx === 0 ? -22 : -16}
              stroke="#111827"
              strokeWidth="4"
              strokeLinecap="round"
            />
          ) : mood === "angry" ? (
            <line
              x1={idx === 0 ? -12 : -10}
              y1={idx === 0 ? -22 : -14}
              x2={idx === 0 ? 10 : 12}
              y2={idx === 0 ? -14 : -22}
              stroke="#111827"
              strokeWidth="4.5"
              strokeLinecap="round"
            />
          ) : null}
        </g>
      ))}
    </svg>
  );
};
