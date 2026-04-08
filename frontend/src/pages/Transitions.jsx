import { ArrowRightLeft, GitBranch, Zap, Layers, ChevronRight } from 'lucide-react';
import PageContainer from '../components/PageContainer';

export default function Transitions() {
  const transitions = [
    { from: 'READING', to: 'ESSAY', count: 234, percentage: 45, trend: '+12%' },
    { from: 'ESSAY', to: 'READING', count: 189, percentage: 32, trend: '+5%' },
    { from: 'NAVIGATION', to: 'READING', count: 156, percentage: 28, trend: '-2%' },
    { from: 'ANNOTATION', to: 'ESSAY', count: 98, percentage: 18, trend: '+8%' },
  ];

  return (
    <PageContainer
      title="Transitions"
      description="In-depth analysis of behavioral state changes and cognitive flow patterns"
    >
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Transition Stats */}
        <div className="lg:col-span-1 space-y-6">
          <div className="glass-card p-8 scale-in card-stagger-1 border-primary/20 bg-surface-premium">
            <div className="flex items-center gap-3 mb-6">
              <div className="p-2.5 rounded-xl bg-primary shadow-premium text-white">
                <GitBranch size={18} />
              </div>
              <span className="text-[10px] font-bold text-secondary-light uppercase tracking-widest opacity-70">Total Transitions</span>
            </div>
            <p className="text-4xl font-display font-bold text-white mb-2 tracking-tight">1,847</p>
            <div className="flex items-center gap-2">
              <span className="text-[10px] font-bold px-2 py-0.5 rounded-md bg-accent-teal/10 text-accent-teal">+12%</span>
              <p className="text-xs text-content-subtle">comp. last session</p>
            </div>
          </div>

          <div className="glass-card p-8 scale-in card-stagger-2">
            <div className="flex items-center gap-3 mb-6">
              <div className="p-2.5 rounded-xl bg-surface-premium text-secondary">
                <Zap size={18} />
              </div>
              <span className="text-[10px] font-bold text-secondary-light uppercase tracking-widest opacity-70">Avg Flow Rate</span>
            </div>
            <p className="text-4xl font-display font-bold text-white mb-2 tracking-tight">23/min</p>
            <p className="text-xs text-content-subtle">Peak: 42/min @ 22m</p>
          </div>
        </div>

        {/* Transition List */}
        <div className="lg:col-span-2 glass-card p-10 scale-in card-stagger-3 relative overflow-hidden">
          <div className="absolute top-0 right-0 p-10 -z-10 opacity-10 transform translate-x-32 -translate-y-32">
            <ArrowRightLeft className="w-96 h-96 text-primary" />
          </div>
          
          <div className="flex items-center justify-between mb-10">
            <div>
              <h3 className="text-xl font-display font-bold text-white mb-1">Pedagogical Flow Patterns</h3>
              <p className="text-xs text-content-muted">Mapping transitions between behavioral states</p>
            </div>
            <button className="text-xs font-bold text-primary-light hover:text-white transition-colors flex items-center gap-1 group">
              View Detailed Matrix <ChevronRight size={14} className="transform group-hover:translate-x-1 transition-transform" />
            </button>
          </div>

          <div className="space-y-6">
            {transitions.map((transition, index) => (
              <div key={index} className="flex items-center gap-6 p-4 rounded-2xl bg-surface-premium border border-white/5 hover:bg-surface-card transition-all group cursor-pointer shadow-premium">
                <div className="flex items-center gap-4 flex-1">
                  <div className="px-4 py-2 bg-surface-card rounded-xl text-xs font-bold text-white border border-white/5 shadow-premium group-hover:border-primary/20 transition-all">
                    {transition.from}
                  </div>
                  <ArrowRightLeft className="w-5 h-5 text-content-subtle group-hover:text-primary-light transition-colors" />
                  <div className="px-4 py-2 bg-primary rounded-xl text-xs font-bold text-white border border-primary/20 shadow-premium transition-all">
                    {transition.to}
                  </div>
                </div>
                
                <div className="text-right flex items-center gap-8">
                  <div>
                    <p className="text-sm font-bold text-white tracking-tight">{transition.count}</p>
                    <p className="text-[10px] text-accent-teal font-bold">{transition.trend}</p>
                  </div>
                  <div className="w-32">
                    <div className="flex justify-between mb-1.5">
                      <span className="text-[10px] font-bold text-content-subtle">Intensity</span>
                      <span className="text-[10px] font-bold text-white">{transition.percentage}%</span>
                    </div>
                    <div className="w-full h-1.5 bg-background rounded-full overflow-hidden">
                      <div
                        className="h-full bg-primary rounded-full transition-all duration-1000"
                        style={{ width: `${transition.percentage}%` }}
                      />
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </PageContainer>
  );
}
