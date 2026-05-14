import { X } from 'lucide-react';

interface SemesterModalProps {
  open: boolean;
  semesters: number[];
  selected: number[];
  onToggle: (sem: number) => void;
  onSelectAll: () => void;
  onClose: () => void;
}

export function SemesterModal({ open, semesters, selected, onToggle, onSelectAll, onClose }: SemesterModalProps) {
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/30" onClick={onClose}>
      <div
        className="bg-white rounded-lg shadow-xl w-full max-w-sm mx-4 p-5"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-semibold text-gray-900">Выберите семестры</h3>
          <button onClick={onClose} className="p-1 hover:bg-gray-100 rounded">
            <X className="w-4 h-4 text-gray-500" />
          </button>
        </div>

        <button
          onClick={onSelectAll}
          className="w-full mb-3 px-3 py-1.5 text-xs font-medium text-gray-600 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
        >
          Выбрать все
        </button>

        <div className="space-y-2 max-h-48 overflow-y-auto">
          {semesters.map((sem) => (
            <label
              key={sem}
              className="flex items-center gap-3 px-2 py-1.5 rounded-md hover:bg-gray-50 cursor-pointer"
            >
              <input
                type="checkbox"
                checked={selected.includes(sem)}
                onChange={() => onToggle(sem)}
                className="w-4 h-4 rounded border-gray-300 text-gray-900 focus:ring-gray-900"
              />
              <span className="text-sm text-gray-700">{sem}-й семестр</span>
            </label>
          ))}
        </div>

        <div className="mt-4 flex justify-end">
          <span className="text-xs text-gray-400">
            Выбрано: {selected.length} из {semesters.length}
          </span>
        </div>
      </div>
    </div>
  );
}
