import { useId } from "react";

/** SimoFlow's app icon (the layered glass S), used where onboarding shows the app waving hello. */
const SimoFlowMascot = ({ className = "" }: { className?: string }) => {
  // Several copies can be on screen at once; gradient ids must not collide.
  const id = useId().replace(/:/g, "");
  return (
    <svg
      viewBox="100 100 824 824"
      className={className}
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <defs>
        <linearGradient id={`${id}-tile`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#E3E7EE" />
        </linearGradient>
        <linearGradient id={`${id}-top`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#5AC8FA" />
          <stop offset="1" stopColor="#0A84FF" />
        </linearGradient>
        <linearGradient id={`${id}-bottom`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#0A84FF" />
          <stop offset="1" stopColor="#5E5CE6" />
        </linearGradient>
      </defs>
      <rect
        x="100"
        y="100"
        width="824"
        height="824"
        rx="185"
        fill={`url(#${id}-tile)`}
      />
      <g strokeWidth={104} strokeLinecap="round" strokeOpacity={0.9}>
        <path d="M609 344A112 112 0 1 0 512 512" stroke={`url(#${id}-top)`} />
        <path
          d="M512 512A112 112 0 1 1 415 680"
          stroke={`url(#${id}-bottom)`}
        />
      </g>
    </svg>
  );
};

export default SimoFlowMascot;
