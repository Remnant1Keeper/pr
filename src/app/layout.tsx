import type { ReactNode } from 'react';
import './globals.css';
export const metadata = {title: 'Vector AI · Desktop'};
export default function Layout({children}: {children: ReactNode}) {
  return <html lang="ru"><body className="bg-[#0e1017] text-slate-200 antialiased">{children}</body></html>;
}
