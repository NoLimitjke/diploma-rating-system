import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileSpreadsheet, X, CheckCircle, AlertCircle } from 'lucide-react';
import { cn, formatFileSize } from '../../utils';
import type { UploadedFile } from '../../types';

interface UploadDropzoneProps {
  onFileSelect: (file: File) => void;
  file: UploadedFile | null;
  maxSize?: number;
  label: string;
  description: string;
}

export function UploadDropzone({
  onFileSelect,
  file,
  maxSize = 10 * 1024 * 1024,
  label,
  description,
}: UploadDropzoneProps) {
  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      if (acceptedFiles.length > 0) {
        onFileSelect(acceptedFiles[0]);
      }
    },
    [onFileSelect]
  );

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: {
      'application/vnd.ms-excel': ['.xls'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
    },
    maxSize,
    multiple: false,
    disabled: file?.status === 'uploading',
  });

  const isUploading = file?.status === 'uploading';
  const isSuccess = file?.status === 'success';
  const isError = file?.status === 'error';

  return (
    <div className="w-full">
      {!file ? (
        <div
          {...getRootProps()}
          className={cn(
            'relative border-2 border-dashed rounded-lg p-8 text-center cursor-pointer',
            'transition-all duration-200 ease-out',
            'hover:border-gray-300 hover:bg-gray-50/50',
            isDragActive && !isDragReject && 'border-gray-400 bg-gray-50',
            isDragReject && 'border-red-300 bg-red-50',
            isUploading && 'pointer-events-none opacity-60'
          )}
        >
          <input {...getInputProps()} />
          <div className="flex flex-col items-center gap-3">
            <div className={cn(
              'p-3 rounded-full transition-colors duration-200',
              isDragActive ? 'bg-gray-100' : 'bg-gray-50'
            )}>
              <Upload className="w-6 h-6 text-gray-400" />
            </div>
            <div>
              <p className="text-sm font-medium text-gray-700">{label}</p>
              <p className="text-xs text-gray-500 mt-1">{description}</p>
            </div>
            <p className="text-xs text-gray-400">
              Перетащите файл или нажмите для выбора
            </p>
          </div>
        </div>
      ) : (
        <div className={cn(
          'relative border rounded-lg p-4 transition-all duration-200',
          isSuccess && 'border-green-200 bg-green-50/50',
          isError && 'border-red-200 bg-red-50/50',
          isUploading && 'border-gray-200 bg-gray-50'
        )}>
          <div className="flex items-center gap-4">
            <div className={cn(
              'p-2.5 rounded-lg',
              isSuccess && 'bg-green-100',
              isError && 'bg-red-100',
              isUploading && 'bg-gray-100'
            )}>
              <FileSpreadsheet className={cn(
                'w-5 h-5',
                isSuccess && 'text-green-600',
                isError && 'text-red-600',
                isUploading && 'text-gray-500'
              )} />
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900 truncate">
                {file.name}
              </p>
              <div className="flex items-center gap-2 mt-0.5">
                {isUploading ? (
                  <>
                    <div className="flex-1 h-1.5 bg-gray-200 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-gray-400 rounded-full transition-all duration-300"
                        style={{ width: `${file.progress}%` }}
                      />
                    </div>
                    <span className="text-xs text-gray-500">{file.progress}%</span>
                  </>
                ) : (
                  <>
                    <span className="text-xs text-gray-500">{formatFileSize(file.size)}</span>
                    {isSuccess && (
                      <span className="flex items-center gap-1 text-xs text-green-600">
                        <CheckCircle className="w-3 h-3" /> Загружено
                      </span>
                    )}
                    {isError && (
                      <span className="flex items-center gap-1 text-xs text-red-600">
                        <AlertCircle className="w-3 h-3" /> {file.error}
                      </span>
                    )}
                  </>
                )}
              </div>
            </div>
            {!isUploading && (
              <button
                onClick={(e) => {
                  e.stopPropagation();
                }}
                className="p-1.5 rounded-md text-gray-400 hover:text-gray-600 hover:bg-gray-100 transition-colors"
              >
                <X className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}