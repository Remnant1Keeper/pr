import Image from 'next/image';

export default function DesktopPreview() {
  return <main className="flex min-h-dvh flex-col items-center justify-center">
    <Image priority unoptimized src="/Vector-AI.png" width={1440} height={900} alt="Снимок окна настольного приложения Vector AI" className="w-full max-h-[calc(100dvh-64px)] object-contain" />
    <footer className="flex w-full max-w-[1440px] flex-wrap items-center gap-5 border-t border-white/10 px-5 py-3 text-sm">
      <span className="mr-auto text-slate-400">Vector AI · Снимок окна PySide6</span>
      <a download href="/NOCA.txt" className="hover:underline">NOCA.txt</a>
      <a download href="/Vector-AI.patch" className="hover:underline">Git-патч</a>
      <a download href="/Vector-AI.zip" className="rounded-lg bg-[#5865d7] px-4 py-2 font-medium text-white hover:bg-[#6875ec]">↓ Скачать исходники</a>
    </footer>
  </main>;
}
