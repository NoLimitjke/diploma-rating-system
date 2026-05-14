import { useState, useRef, useEffect } from 'react';
import { ChevronDown } from 'lucide-react';

interface GroupSelectProps {
  groups: string[];
  selected: string | null;
  onSelect: (group: string) => void;
}

export function GroupSelect({ groups, selected, onSelect }: GroupSelectProps) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  return (
    <div ref={ref} className="relative">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between px-4 py-2.5 bg-white border border-gray-200 rounded-md text-sm hover:border-gray-300 transition-colors"
      >
        <span className={selected ? 'text-gray-900' : 'text-gray-400'}>
          {selected || 'Выберите группу'}
        </span>
        <ChevronDown className={`w-4 h-4 text-gray-400 transition-transform ${open ? 'rotate-180' : ''}`} />
      </button>
      {open && (
        <div className="absolute z-20 mt-1 w-full bg-white border border-gray-200 rounded-md shadow-lg max-h-48 overflow-y-auto">
          {groups.map((g) => (
            <button
              key={g}
              onClick={() => { onSelect(g); setOpen(false); }}
              className={`w-full text-left px-4 py-2 text-sm hover:bg-gray-50 transition-colors ${
                selected === g ? 'bg-gray-100 font-medium text-gray-900' : 'text-gray-700'
              }`}
            >
              {g}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
