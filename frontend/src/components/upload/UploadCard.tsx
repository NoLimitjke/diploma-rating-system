import { FileSpreadsheet, BookOpen } from 'lucide-react';
import { UploadDropzone } from './UploadDropzone';
import type { UploadedFile } from '../../types';

interface UploadCardProps {
  type: 'grades' | 'curriculum';
  file: UploadedFile | null;
  onFileSelect: (file: File) => void;
}

const cardConfig = {
  grades: {
    label: 'Оценки студентов',
    description: 'Файл с текущими оценками студентов (Группа 1.xls)',
    icon: FileSpreadsheet,
    color: 'blue',
  },
  curriculum: {
    label: 'Учебный план',
    description: 'Файл с учебным планом (План АСУ-22-1б.xls)',
    icon: BookOpen,
    color: 'purple',
  },
};

const colorClasses = {
  blue: {
    bg: 'bg-blue-50',
    text: 'text-blue-600',
    border: 'border-blue-100',
    ring: 'focus-within:ring-blue-200',
  },
  purple: {
    bg: 'bg-purple-50',
    text: 'text-purple-600',
    border: 'border-purple-100',
    ring: 'focus-within:ring-purple-200',
  },
};

export function UploadCard({ type, file, onFileSelect }: UploadCardProps) {
  const config = cardConfig[type];
  const colors = colorClasses[config.color as keyof typeof colorClasses];
  const Icon = config.icon;

  return (
    <div className="relative">
      <div className="flex items-center gap-3 mb-3">
        <div className={`p-2 rounded-lg ${colors.bg}`}>
          <Icon className={`w-4 h-4 ${colors.text}`} />
        </div>
        <div>
          <h3 className="text-sm font-semibold text-gray-900">{config.label}</h3>
          <p className="text-xs text-gray-500">{config.description}</p>
        </div>
      </div>
      <UploadDropzone
        onFileSelect={onFileSelect}
        file={file}
        label={config.label}
        description={config.description}
      />
    </div>
  );
}