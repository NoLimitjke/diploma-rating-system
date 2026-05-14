import { useCallback } from 'react';
import { GraduationCap, RefreshCw } from 'lucide-react';
import { PageHeader } from '../components/layout';
import { UploadCard } from '../components/upload';
import { ProcessingStatus } from '../components/status';
import { ResultsTable } from '../components/table';
import { Button } from '../components/ui';
import { useAppStore } from '../store';
import { importApi, calculationApi, exportApi } from '../api';
import type { UploadedFile, StudentCalculationResult } from '../types';

function generateId() {
  return Math.random().toString(36).substring(2, 15);
}

export function MainPage() {
  const {
    gradesFile,
    curriculumFile,
    processingState,
    results,
    setGradesFile,
    setCurriculumFile,
    setProcessingState,
    setResults,
    reset,
  } = useAppStore();

  const handleFileSelect = useCallback(
    (type: 'grades' | 'curriculum') => async (file: File) => {
      const uploadedFile: UploadedFile = {
        id: generateId(),
        name: file.name,
        size: file.size,
        type,
        status: 'uploading',
        progress: 0,
      };

      if (type === 'grades') {
        setGradesFile(uploadedFile);
      } else {
        setCurriculumFile(uploadedFile);
      }

      setProcessingState({
        status: 'uploading',
        progress: 10,
        message: `Загрузка файла ${file.name}...`,
      });

      try {
        setProcessingState({
          status: 'validating',
          progress: 30,
          message: 'Проверка файла...',
        });

        const response = await importApi.uploadFile(file);
        
        setProcessingState({
          status: 'parsing',
          progress: 50,
          message: 'Обработка данных...',
        });

        const processedFile: UploadedFile = {
          id: response.id,
          name: file.name,
          size: file.size,
          type,
          status: 'success',
          progress: 100,
        };

        if (type === 'grades') {
          setGradesFile(processedFile);
        } else {
          setCurriculumFile(processedFile);
        }

        if (type === 'curriculum') {
          setProcessingState({
            status: 'calculating',
            progress: 70,
            message: 'Расчёт результатов...',
          });

          if (gradesFile?.status === 'success' && processedFile.status === 'success') {
            await processWithBackend();
          }
        }
      } catch (error) {
        const errorFile: UploadedFile = {
          id: generateId(),
          name: file.name,
          size: file.size,
          type,
          status: 'error',
          progress: 0,
          error: error instanceof Error ? error.message : 'Ошибка загрузки',
        };

        if (type === 'grades') {
          setGradesFile(errorFile);
        } else {
          setCurriculumFile(errorFile);
        }

        setProcessingState({
          status: 'failed',
          progress: 0,
          message: error instanceof Error ? error.message : 'Ошибка при загрузке файла',
        });
      }
    },
    [setGradesFile, setCurriculumFile, setProcessingState, gradesFile]
  );

  const processWithBackend = async () => {
    try {
      setProcessingState({
        status: 'calculating',
        progress: 80,
        message: 'Запрос результатов расчёта...',
      });

      const results = await calculationApi.getResults('default-group');
      
      const mappedResults: StudentCalculationResult[] = results.results.map((r: any) => ({
        student_id: r.student_id,
        student_name: r.student_name,
        student_number: r.student_number,
        gpa: r.gpa,
        qualified: r.qualified,
        reasons: r.reasons || [],
        state_exam_grade: r.state_exam_grade,
        vkr_grade: r.vkr_grade,
      }));

      setResults(mappedResults);

      setProcessingState({
        status: 'completed',
        progress: 100,
        message: `Расчёт завершён. Найдено ${results.total_students} студентов, из них ${results.qualified_count} имеют право на красный диплом`,
      });
    } catch (error) {
      setProcessingState({
        status: 'failed',
        progress: 0,
        message: error instanceof Error ? error.message : 'Ошибка при расчёте результатов',
      });
    }
  };

  const handleReset = () => {
    reset();
  };

  const handleExport = async () => {
    if (results.length === 0) return;

    try {
      const blob = await exportApi.downloadReport('default-group');
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `red_diploma_report_${new Date().toISOString().split('T')[0]}.xlsx`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      console.error('Export failed:', error);
    }
  };

  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-6xl mx-auto px-6 py-10">
        <div className="flex items-center gap-3 mb-10">
          <div className="p-2.5 bg-gray-900 rounded-lg">
            <GraduationCap className="w-6 h-6 text-white" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-gray-900">Деканат</h2>
            <p className="text-xs text-gray-500">Система красного диплома</p>
          </div>
        </div>

        <PageHeader
          title="Красный диплом"
          description="Загрузите файлы с оценками студентов и учебным планом для определения права на красный диплом"
        />

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
          <UploadCard
            type="grades"
            file={gradesFile}
            onFileSelect={handleFileSelect('grades')}
          />
          <UploadCard
            type="curriculum"
            file={curriculumFile}
            onFileSelect={handleFileSelect('curriculum')}
          />
        </div>

        {processingState.status !== 'idle' && (
          <div className="mb-8">
            <ProcessingStatus state={processingState} />
          </div>
        )}

        {processingState.status === 'completed' && results.length > 0 ? (
          <div className="animate-fade-in">
            <ResultsTable results={results} onExport={handleExport} />
          </div>
        ) : null}

        {processingState.status === 'completed' && (
          <div className="mt-6 flex justify-center">
            <Button variant="secondary" onClick={handleReset}>
              <RefreshCw className="w-4 h-4" />
              Начать заново
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}