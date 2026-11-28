/** The menu bar icon, drawn from src-tauri/resources/tray_*.png; uses currentColor like a macOS template image. */
type TrayIconState = "idle" | "recording" | "transcribing";

const S_TOP = "M609 344A112 112 0 1 0 512 512";
const S_BOTTOM = "M512 512A112 112 0 1 1 415 680";
const BAR_HEIGHTS = [150, 300, 420, 300, 150];

/** A filled disc with the state's shape cut out, as in the tray PNGs. */
const Disc = ({ id, cut }: { id: string; cut: React.ReactNode }) => (
  <>
    <mask id={id}>
      <rect width="1024" height="1024" fill="#fff" />
      {cut}
    </mask>
    <circle cx="512" cy="512" r="350" mask={`url(#${id})`} />
  </>
);

const TrayIcon = ({
  state,
  size,
}: {
  state: TrayIconState;
  size: number | string;
}) => (
  <svg
    width={size}
    height={size}
    viewBox="152 152 720 720"
    className="fill-current stroke-current"
    xmlns="http://www.w3.org/2000/svg"
  >
    {state === "idle" && (
      <g fill="none" strokeWidth={100} strokeLinecap="round">
        <path d={S_TOP} />
        <path d={S_BOTTOM} strokeOpacity={0.55} />
      </g>
    )}
    {state === "recording" && (
      <Disc
        id="tray-recording"
        cut={BAR_HEIGHTS.map((h, i) => (
          <rect
            key={i}
            x={292 + i * 96}
            y={512 - h / 2}
            width="56"
            height={h}
            rx="28"
            fill="#000"
            stroke="none"
          />
        ))}
      />
    )}
    {state === "transcribing" && (
      <Disc
        id="tray-transcribing"
        cut={[382, 512, 642].map((cx) => (
          <circle key={cx} cx={cx} cy="512" r="46" fill="#000" stroke="none" />
        ))}
      />
    )}
  </svg>
);

export default TrayIcon;
