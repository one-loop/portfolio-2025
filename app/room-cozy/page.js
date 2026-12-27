import RoomDraft from '../../src/views/RoomDraft';

export const metadata = {
  title: 'Cozy room',
  robots: { index: false, follow: false },
};

export default function Page() {
  return <RoomDraft room="cozy" />;
}
