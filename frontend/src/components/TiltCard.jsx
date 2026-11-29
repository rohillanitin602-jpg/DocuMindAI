import { useRef } from "react";

export default function TiltCard({ children, className = "", ...rest }) {
  const ref = useRef(null);
  const move = (e) => {
    const el = ref.current;
    const r = el.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width - 0.5;
    const y = (e.clientY - r.top) / r.height - 0.5;
    el.style.transform = `perspective(800px) rotateX(${(-y * 10).toFixed(2)}deg) rotateY(${(x * 12).toFixed(2)}deg) translateZ(6px)`;
  };
  const leave = () => (ref.current.style.transform = "");
  return (
    <div ref={ref} className={`glass tilt ${className}`} onMouseMove={move} onMouseLeave={leave} {...rest}>
      {children}
    </div>
  );
}
