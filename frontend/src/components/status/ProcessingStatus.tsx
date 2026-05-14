import { Loader2, CheckCircle, XCircle, AlertCircle, FileSpreadsheet } from 'lucide-react';
import { cn } from '../../utils';
import type { ProcessingState } from '../../types';

interface ProcessingStatusProps {
  state: ProcessingState;
}

const statusConfig = {
  idle: {
    icon: FileSpreadsheet,
    label: 'Готов к загрузке',
    color: 'text-gray-400',
    bg: 'bg-gray-50',
  },
  uploading: {
    icon: Loader2,
    label: 'Загрузка файлов',
    color: 'text-blue-600',
    bg: 'bg-blue-50',
  },
  validating: {
    icon: Loader2,
    label: 'Проверка файлов',
    color: 'text-blue-600',
    bg: 'bg-blue-50',
  },
  parsing: {
    icon: Loader2,
    label: 'Обработка данных',
    color: 'text-blue-600',
    bg: 'bg-blue-50',
  },
  calculating: {
    icon: Loader2,
    label: 'Расчёт результатов',
    color: 'text-blue-600',
    bg: 'bg-blue-50',
  },
  completed: {
    icon: CheckCircle,
    label: 'Готово',
    color: 'text-green-600',
    bg: 'bg-green-50',
  },
  failed: {
    icon: XCircle,
    label: 'Ошибка',
    color: 'text-red-600',
    bg: 'bg-red-50',
  },
};

export function ProcessingStatus({ state }: ProcessingStatusProps) {
  const config = statusConfig[state.status];
  const Icon = config.icon;

  return (
    <div className={cn('rounded-lg p-4 border', config.bg, 'border-transparent')}>
      <div className="flex items-center gap-3">
        {state.status === 'completed' ? (
          <CheckCircle className={cn('w-5 h-5', config.color)} />
        ) : state.status === 'failed' ? (
          <XCircle className={cn('w-5 h-5', config.color)} />
        ) : (
          <Icon className={cn('w-5 h-5 animate-spin', config.color)} />
        )}
        <div className="flex-1">
          <p className="text-sm font-medium text-gray-900">{config.label}</p>
          <p className="text-xs text-gray-500 mt-0.5">{state.message}</p>
        </div>
      </div>
      {state.status !== 'idle' && state.status !== 'completed' && state.status !== 'failed' && (
        <div className="mt-3">
          <div className="h-1.5 bg-gray-200 rounded-full overflow-hidden">
            <div
              className="h-full bg-gray-400 rounded-full transition-all duration-500"
              style={{ width: `${state.progress}%` }}
            />
          </div>
          <p className="text-xs text-gray-400 mt-1.5">{state.progress}%</p>
        </div>
      )}
      {state.status === 'failed' && state.message && (
        <div className="mt-3 flex items-start gap-2 p-3 bg-red-50 rounded-md">
          <AlertCircle className="w-4 h-4 text-red-500 mt-0.5 flex-shrink-0" />
          <p className="text-xs text-red-700">{state.message}</p>
        </div>
      )}
    </div>
  );
}