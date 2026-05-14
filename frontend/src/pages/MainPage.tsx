import { useCallback, useEffect, useState } from 'react';
import { GraduationCap, RefreshCw, BarChart3, Upload } from 'lucide-react';
import { PageHeader } from '../components/layout';
import { UploadCard } from '../components/upload';
import { ProcessingStatus } from '../components/status';
import { ResultsTable } from '../components/table';
import { Button } from '../components/ui';
import { GroupSelect } from '../components/analyze/GroupSelect';
import { SemesterModal } from '../components/analyze/SemesterModal';
import { AnalyzeTable } from '../components/analyze/AnalyzeTable';
import { useAppStore } from '../store';
import { useCalculationStore } from '../store/useCalculationStore';
import { importApi, calculationApi, exportApi, analyzeApi } from '../api';
import type { UploadedFile, StudentCalculationResult } from '../types';
import { cn } from '../utils';

function generateId() {
  return Math.random().toString(36).substring(2, 15);
}

export function MainPage() {
  const [tab, setTab] = useState<'upload' | 'analyze'>('upload');

  // Upload state
  const {
    gradesFile, curriculumFile, processingState, results, curriculumInfo,
    setGradesFile, setCurriculumFile, setProcessingState, setResults, setCurriculumInfo, reset,
  } = useAppStore();

  // Analyze state
  const {
    groups, selectedGroup, availableSemesters, selectedSemesters, results: analyzeResults,
    isLoading, error,
    setGroups, setSelectedGroup, setAvailableSemesters, setSelectedSemesters,
    toggleSemester, selectAllSemesters, setResults: setAnalyzeResults, setIsLoading, setError,
  } = useCalculationStore();

  const [semesterModalOpen, setSemesterModalOpen] = useState(false);

  // Load groups on analyze tab
  useEffect(() => {
    if (tab === 'analyze' && groups.length === 0) {
      analyzeApi.listGroups().then((r) => setGroups(r.groups)).catch(() => {});
    }
  }, [tab]);

  // Handle group selection
  const handleGroupSelect = async (group: string) => {
    setSelectedGroup(group);
    setIsLoading(true);
    setError(null);
    try {
      const sem = await analyzeApi.listSemesters(group);
      setAvailableSemesters(sem.semesters);
    } catch {
      setError('Не удалось загрузить семестры');
    }
    setIsLoading(false);
  };

  // Handle analyze
  const handleAnalyze = async () => {
    if (!selectedGroup || selectedSemesters.length === 0) return;
    setIsLoading(true);
    setError(null);
    try {
      const res = await analyzeApi.analyze(selectedGroup, selectedSemesters);
      setAnalyzeResults(res.students);
    } catch {
      setError('Ошибка при анализе');
    }
    setIsLoading(false);
  };

  // Upload handlers
  const handleFileSelect = useCallback(
    (type: 'grades' | 'curriculum') => async (file: File) => {
      const uploadedFile: UploadedFile = { id: generateId(), name: file.name, size: file.size, type, status: 'uploading', progress: 0 };
      if (type === 'grades') setGradesFile(uploadedFile);
      else setCurriculumFile(uploadedFile);

      setProcessingState({ status: 'uploading', progress: 10, message: `Загрузка файла ${file.name}...` });
      try {
        setProcessingState({ status: 'validating', progress: 30, message: 'Проверка файла...' });
        const response = await importApi.uploadFile(file);
        setProcessingState({ status: 'parsing', progress: 50, message: 'Обработка данных...' });
        const processedFile: UploadedFile = { id: response.id, name: file.name, size: file.size, type, status: 'success', progress: 100, groupName: response.group_name };

        if (type === 'grades') {
          setGradesFile(processedFile);
          if (response.group_name) await processWithBackend(response.group_name);
        } else {
          setCurriculumFile(processedFile);
          const groupName = gradesFile?.groupName || response.group_name;
          if (groupName) {
            setProcessingState({ status: 'calculating', progress: 70, message: 'Расчёт результатов...' });
            await processWithBackend(groupName);
          }
        }
      } catch (err) {
        const ef: UploadedFile = { id: generateId(), name: file.name, size: file.size, type, status: 'error', progress: 0, error: err instanceof Error ? err.message : 'Ошибка загрузки' };
        if (type === 'grades') setGradesFile(ef); else setCurriculumFile(ef);
        setProcessingState({ status: 'failed', progress: 0, message: err instanceof Error ? err.message : 'Ошибка при загрузке файла' });
      }
    },
    [setGradesFile, setCurriculumFile, setProcessingState, gradesFile]
  );

  const processWithBackend = async (groupName: string) => {
    try {
      setProcessingState({ status: 'calculating', progress: 80, message: 'Запрос результатов расчёта...' });
      const res = await calculationApi.getResults(groupName);
      const mapped: StudentCalculationResult[] = res.results.map((r: any) => ({
        student_id: r.student_id, student_name: r.student_name, student_number: r.student_number,
        gpa: r.gpa, qualified: r.qualified, reasons: r.reasons || [],
        state_exam_grade: r.state_exam_grade, vkr_grade: r.vkr_grade,
      }));
      setResults(mapped);
      if (res.curriculum) setCurriculumInfo(res.curriculum);
      setProcessingState({ status: 'completed', progress: 100, message: `Расчёт завершён. Найдено ${res.total_students} студентов, из них ${res.qualified_count} имеют право на красный диплом` });
    } catch (err) {
      setProcessingState({ status: 'failed', progress: 0, message: err instanceof Error ? err.message : 'Ошибка при расчёте' });
    }
  };

  const handleExport = async () => {
    if (results.length === 0) return;
    const groupName = gradesFile?.groupName;
    if (!groupName) return;
    try {
      const blob = await exportApi.downloadReport(groupName);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a'); a.href = url;
      a.download = `report_${new Date().toISOString().split('T')[0]}.xlsx`;
      document.body.appendChild(a); a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch { /* ignore */ }
  };

  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-6xl mx-auto px-6 py-10">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-gray-900 rounded-lg">
              <GraduationCap className="w-6 h-6 text-white" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-gray-900">Деканат</h2>
              <p className="text-xs text-gray-500">Система красного диплома</p>
            </div>
          </div>
          {/* Tabs */}
          <div className="flex gap-1 bg-gray-100 rounded-lg p-0.5">
            <button onClick={() => setTab('upload')} className={cn('flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-md transition-colors', tab === 'upload' ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-700')}>
              <Upload className="w-4 h-4" /> Загрузка
            </button>
            <button onClick={() => setTab('analyze')} className={cn('flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-md transition-colors', tab === 'analyze' ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-700')}>
              <BarChart3 className="w-4 h-4" /> Анализ
            </button>
          </div>
        </div>

        {/* Upload Tab */}
        {tab === 'upload' && (
          <>
            <PageHeader title="Красный диплом" description="Загрузите файлы с оценками студентов и учебным планом для определения права на красный диплом" />
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
              <UploadCard type="grades" file={gradesFile} onFileSelect={handleFileSelect('grades')} />
              <UploadCard type="curriculum" file={curriculumFile} onFileSelect={handleFileSelect('curriculum')} />
            </div>
            {processingState.status !== 'idle' && <div className="mb-8"><ProcessingStatus state={processingState} /></div>}
            {processingState.status === 'completed' && results.length > 0 && (
              <div className="animate-fade-in space-y-4">
                {curriculumInfo && (
                  <div className="bg-gray-50 border border-gray-100 rounded-lg p-4 text-sm">
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                      <div><p className="text-xs text-gray-500">Направление</p><p className="font-medium text-gray-900">{curriculumInfo.field_of_study || '—'}</p></div>
                      <div><p className="text-xs text-gray-500">Профиль</p><p className="font-medium text-gray-900">{curriculumInfo.program_profile || '—'}</p></div>
                      <div><p className="text-xs text-gray-500">Кафедра</p><p className="font-medium text-gray-900">{curriculumInfo.department || '—'}</p></div>
                      <div><p className="text-xs text-gray-500">Форма / Срок</p><p className="font-medium text-gray-900">{curriculumInfo.education_form || '—'}{curriculumInfo.duration_of_study ? `, ${curriculumInfo.duration_of_study}` : ''}</p></div>
                    </div>
                  </div>
                )}
                <ResultsTable results={results} onExport={handleExport} />
              </div>
            )}
            {processingState.status === 'completed' && (
              <div className="mt-6 flex justify-center">
                <Button variant="secondary" onClick={reset}><RefreshCw className="w-4 h-4" /> Начать заново</Button>
              </div>
            )}
          </>
        )}

        {/* Analyze Tab */}
        {tab === 'analyze' && (
          <div className="space-y-6">
            <PageHeader title="Анализ успеваемости" description="Выберите группу и семестры для расчёта среднего балла и проверки права на красный диплом" />

            <div className="flex items-end gap-4 flex-wrap">
              <div className="w-64">
                <label className="block text-xs font-medium text-gray-500 mb-1.5">Группа</label>
                <GroupSelect groups={groups} selected={selectedGroup} onSelect={handleGroupSelect} />
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-500 mb-1.5">Семестры</label>
                <button
                  onClick={() => setSemesterModalOpen(true)}
                  disabled={!selectedGroup}
                  className="px-4 py-2.5 text-sm bg-white border border-gray-200 rounded-md hover:border-gray-300 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                >
                  {selectedSemesters.length > 0
                    ? `Выбрано ${selectedSemesters.length} из ${availableSemesters.length}`
                    : 'Выберите семестры'}
                </button>
              </div>

              <div className="pb-0.5">
                <Button onClick={handleAnalyze} disabled={!selectedGroup || selectedSemesters.length === 0 || isLoading}>
                  {isLoading ? 'Расчёт...' : 'Рассчитать'}
                </Button>
              </div>
            </div>

            {error && <div className="p-3 bg-red-50 text-red-600 text-sm rounded-md">{error}</div>}

            {isLoading && (
              <div className="flex items-center gap-3 text-sm text-gray-500 py-8 justify-center">
                <div className="w-5 h-5 border-2 border-gray-300 border-t-gray-900 rounded-full animate-spin" />
                Загрузка...
              </div>
            )}

            {!isLoading && analyzeResults.length > 0 && <AnalyzeTable students={analyzeResults} />}

            <SemesterModal
              open={semesterModalOpen}
              semesters={availableSemesters}
              selected={selectedSemesters}
              onToggle={toggleSemester}
              onSelectAll={selectAllSemesters}
              onClose={() => setSemesterModalOpen(false)}
            />
          </div>
        )}
      </div>
    </div>
  );
}
