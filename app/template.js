// A plain CSS animation (see index.css): it starts with the first paint and runs smoothly even while the page is still busy.
export default function Template({ children }) {
  return <div className="page-in">{children}</div>;
}
