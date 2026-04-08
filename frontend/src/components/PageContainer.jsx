export default function PageContainer({ title, description, children, action }) {
  return (
    <div className="min-h-full p-8 lg:p-12 animate-fadeIn page-fade-in relative overflow-y-auto scrollbar-thin">
      {/* Background Decorative Glow */}
      <div className="absolute top-0 right-0 -z-10 w-[500px] h-[500px] bg-primary/10 blur-[120px] rounded-full opacity-50 pointer-events-none"></div>
      
      <div className="max-w-7xl mx-auto">
        {(title || action) && (
          <header className="mb-10 flex flex-col md:flex-row md:items-end justify-between gap-4">
            <div>
              {title && (
                <h2 className="text-3xl font-display font-bold text-white tracking-tight leading-tight">
                  {title}
                </h2>
              )}
              {description && (
                <p className="text-sm text-text-secondary mt-2 max-w-2xl leading-relaxed">
                  {description}
                </p>
              )}
            </div>
            {action && (
              <div className="flex items-center gap-3">
                {action}
              </div>
            )}
          </header>
        )}
        <div className="relative">
          {children}
        </div>
      </div>
    </div>
  );
}
