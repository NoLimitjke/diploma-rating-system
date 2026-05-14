interface PageHeaderProps {
  title: string;
  description?: string;
  actions?: React.ReactNode;
}

export function PageHeader({ title, description, actions }: PageHeaderProps) {
  return (
    <div className="flex items-start justify-between gap-4 mb-8">
      <div className="flex-1">
        <h1 className="text-2xl font-semibold text-gray-900 tracking-tight">{title}</h1>
        {description && (
          <p className="mt-1.5 text-sm text-gray-500 max-w-2xl">{description}</p>
        )}
      </div>
      {actions && <div>{actions}</div>}
    </div>
  );
}