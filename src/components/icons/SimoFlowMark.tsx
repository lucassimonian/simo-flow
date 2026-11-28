/** SimoFlow's S, as in the menu bar icon: top curve solid, bottom see-through. Follows the text colour. */
const TOP = "M609 344A112 112 0 1 0 512 512";
const BOTTOM = "M512 512A112 112 0 1 1 415 680";

const SimoFlowMark = ({
  width,
  height,
}: {
  width?: number | string;
  height?: number | string;
  // The sidebar passes a className for its icons; the mark ignores it.
  className?: string;
}) => (
  <svg
    width={width || 24}
    height={height || 24}
    viewBox="270 222 484 580"
    className="stroke-text"
    fill="none"
    strokeWidth={100}
    strokeLinecap="round"
    xmlns="http://www.w3.org/2000/svg"
    aria-hidden="true"
  >
    <path d={TOP} />
    <path d={BOTTOM} strokeOpacity={0.55} />
  </svg>
);

export default SimoFlowMark;
