import { useState } from 'react';
import { AlertCircle, ChevronDown, ChevronUp } from 'lucide-react';

interface ErrorItem {
  id: string;
  row?: number;
  column?: number;
  message: string;
}

interface ErrorPanelProps {
  errors: ErrorItem[];
  title?: string;
}

export function ErrorPanel({ errors, title = 'Ошибки' }: ErrorPanelProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  if (errors.length === 0) return null;

  return (
    <div className="border border-red-100 rounded-lg overflow-hidden">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full flex items-center justify-between p-4 bg-red-50/50 hover:bg-red-50 transition-colors"
      >
        <div className="flex items-center gap-3">
          <AlertCircle className="w-5 h-5 text-red-500" />
          <span className="text-sm font-medium text-gray-900">
            {title} ({errors.length})
          </span>
        </div>
        {isExpanded ? (
          <ChevronUp className="w-4 h-4 text-gray-400" />
        ) : (
          <ChevronDown className="w-4 h-4 text-gray-400" />
        )}
      </button>
      {isExpanded && (
        <div className="p-4 bg-white border-t border-red-100">
          <div className="space-y-2 max-h-64 overflow-y-auto">
            {errors.map((error) => (
              <div
                key={error.id}
                className="flex items-start gap-2 p-3 bg-red-50/50 rounded-md"
              >
                <div className="flex-1">
                  {error.row !== undefined && error.column !== undefined && (
                    <span className="text-xs text-gray-500 mr-2">
                      Строка {error.row}, Колонка {error.column}
                    </span>
                  )}
                  <p className="text-xs text-red-700">{error.message}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}