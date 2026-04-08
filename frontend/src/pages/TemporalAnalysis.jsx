import { Clock, TrendingUp, Zap, Activity, Info } from 'lucide-react';
import PageContainer from '../components/PageContainer';

export default function TemporalAnalysis() {
  const sessionBins = [
    { label: '0-5m', activity: 25, highlight: false },
    { label: '5-10m', activity: 65, highlight: false },
    { label: '10-15m', activity: 75, highlight: false },
    { label: '15-20m', activity: 85, highlight: true },
    { label: '20-25m', activity: 95, highlight: true },
    { label: '25-30m', activity: 80, highlight: true },
    { label: '30-35m', activity: 45, highlight: false },
    { label: '35-40m', activity: 60, highlight: false },
    { label: '40-44m', activity: 55, highlight: false },
  ];

  return (
    <PageContainer
      title="Temporal Analysis"
      description="Visualizing the evolution of learner behavior across the 45-minute task"
    >
      {/* Dynamic Summary Notification */}
      <div className="mb-8 p-4 rounded-2xl bg-surface-premium border border-primary/20 flex items-start gap-4 animate-slideUp shadow-premium">
        <div className="w-10 h-10 rounded-xl bg-primary flex items-center justify-center flex-shrink-0 shadow-premium">
          <Info className="w-5 h-5 text-white" />
        </div>
        <div>
          <h4 className="text-sm font-bold text-white mb-1">Session Anomaly Detected</h4>
          <p className="text-xs text-content-muted leading-relaxed">
            A significant surge in **ESSAY** actions occurred between minutes 15 and 25, followed by a brief period of transition at minute 32. 
            Engagement remains 18% higher than average during the final phase.
          </p>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        {[
          { label: 'Peak Period', value: '15 - 25m', icon: Clock, color: 'text-primary-light' },
          { label: 'Max Intensity', value: '95%', icon: TrendingUp, color: 'text-accent-teal' },
          { label: 'Avg Pace', value: '1.2 ev/s', icon: Zap, color: 'text-accent-violet' },
          { label: 'Session State', value: 'Complete', icon: Activity, color: 'text-secondary-light' },
        ].map((stat, i) => (
          <div key={i} className="glass-card p-6 scale-in" style={{ animationDelay: `${i * 0.1}s` }}>
            <div className="flex items-center gap-3 mb-3">
              <stat.icon className={`w-4 h-4 ${stat.color}`} />
              <span className="text-[10px] font-bold text-secondary-light uppercase tracking-widest opacity-60">{stat.label}</span>
            </div>
            <p className="text-2xl font-display font-bold text-white">{stat.value}</p>
          </div>
        ))}
      </div>

      {/* Main Chart Visualization */}
      <div className="glass-card p-10 scale-in card-stagger-2">
        <div className="flex items-center justify-between mb-10">
          <div>
            <h3 className="text-lg font-display font-bold text-white mb-1">Session Intensity Map</h3>
            <p className="text-xs text-content-muted">Action density logged across 5-minute intervals</p>
          </div>
          <div className="flex items-center gap-6">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-surface-card border border-white/10"></div>
              <span className="text-[10px] font-bold text-content-subtle uppercase tracking-wider">Baseline</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-primary"></div>
              <span className="text-[10px] font-bold text-content-subtle uppercase tracking-wider">Peak Engagement</span>
            </div>
          </div>
        </div>

        {/* Custom Bar Chart Visualization */}
        <div className="h-72 flex items-end justify-between gap-4 px-4">
          {sessionBins.map((slot, index) => (
            <div key={index} className="flex-1 flex flex-col items-center gap-4 group">
              <div className="relative w-full flex flex-col items-center">
                {/* Tooltip on Hover */}
                <div className="absolute -top-12 opacity-0 group-hover:opacity-100 transition-opacity bg-surface-premium border border-white/10 px-3 py-1.5 rounded-lg shadow-premium z-10 pointer-events-none">
                  <p className="text-[10px] font-bold text-white whitespace-nowrap">{slot.activity}% Intensity</p>
                </div>
                
                {/* Bar */}
                <div
                  className={`w-full rounded-t-2xl transition-all duration-500 relative overflow-hidden ${
                    slot.highlight 
                      ? 'bg-primary shadow-premium group-hover:bg-primary-light group-hover:scale-x-105' 
                      : 'bg-surface-premium group-hover:bg-surface-card'
                  }`}
                  style={{ height: `${(slot.activity / 100) * 280}px` }}
                >
                </div>
              </div>
              <span className={`text-[10px] font-bold tracking-tight transition-colors duration-300 ${
                slot.highlight ? 'text-primary-light' : 'text-content-subtle group-hover:text-white'
              }`}>
                {slot.label}
              </span>
            </div>
          ))}
        </div>
      </div>
    </PageContainer>
  );
}
