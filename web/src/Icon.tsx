type IconName = 'search' | 'chart' | 'book' | 'arrow' | 'close' | 'document' | 'chevron' | 'code' | 'check';

const paths: Record<IconName, string> = {
  search: 'M21 21l-5-5M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Z',
  chart: 'M4 20V4M4 20h17M9 16v-5M14 16V7M19 16v-9',
  book: 'M12 5v15M3 4h5a4 4 0 0 1 4 2 4 4 0 0 1 4-2h5v15h-5a4 4 0 0 0-4 2 4 4 0 0 0-4-2H3Z',
  arrow: 'M5 12h14M13 6l6 6-6 6',
  close: 'M6 6l12 12M18 6 6 18',
  document: 'M14 3H5v18h14V8l-5-5ZM14 3v5h5M8 12h8M8 16h5',
  chevron: 'm7 10 5 5 5-5',
  code: 'm8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16',
  check: 'm5 12 4 4L19 6',
};

export default function Icon({ name, size = 20 }: { name: IconName; size?: number }) {
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor"
    strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" focusable="false">
    <path d={paths[name]} />
  </svg>;
}
