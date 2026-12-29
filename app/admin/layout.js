import { notFound } from 'next/navigation';

export const metadata = {
  title: 'Admin',
  robots: {
    index: false,
    follow: false,
    nocache: true,
    googleBot: {
      index: false,
      follow: false,
      noimageindex: true,
    },
  },
};

// The admin pages change files in the project, so they only exist while developing.
export default function AdminLayout({ children }) {
  if (process.env.NODE_ENV !== 'development') notFound();
  return children;
}
