// ponytail: plain-text wordmark until SimoFlow has a drawn logo.
// The product name is not translated, so it lives outside the i18n files.
const PRODUCT_NAME = "SimoFlow";

const SimoFlowTextLogo = ({
  width,
  height,
  className,
}: {
  width?: number;
  height?: number;
  className?: string;
}) => {
  return (
    <svg
      width={width}
      height={height}
      className={className}
      viewBox="0 0 930 328"
      xmlns="http://www.w3.org/2000/svg"
    >
      <text
        x="465"
        y="220"
        textAnchor="middle"
        fontSize="200"
        fontWeight="700"
        fill="currentColor"
      >
        {PRODUCT_NAME}
      </text>
    </svg>
  );
};

export default SimoFlowTextLogo;
