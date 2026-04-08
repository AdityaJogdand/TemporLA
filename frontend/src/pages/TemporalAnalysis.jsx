import { Clock, TrendingUp, Calendar, Activity } from 'lucide-react';
import PageContainer from '../components/PageContainer';

export default function TemporalAnalysis() {
  const timeSlots = [
    { time: '6 AM', activity: 23 },
    { time: '9 AM', activity: 67 },
    { time: '12 PM', activity: 89 },
    { time: '3 PM', activity: 72 },
    { time: '6 PM', activity: 45 },
    { time: '9 PM', activity: 28 },
  ];

  return (
    <PageContainer
      title="Temporal Analysis"
      description="Time-based patterns and activity trends"
    >
      {/* Stats Row */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <div className="bg-white rounded-xl border border-border p-5">
          <div className="flex items-center gap-2 mb-3">
            <Clock className="w-4 h-4 text-text-secondary" />
            <span className="text-xs font-medium text-text-secondary">Peak Hour</span>
          </div>
          <p className="text-xl font-semibold text-text-primary">12 PM - 1 PM</p>
        </div>
        <div className="bg-white rounded-xl border border-border p-5">
          <div className="flex items-center gap-2 mb-3">
            <TrendingUp className="w-4 h-4 text-text-secondary" />
            <span className="text-xs font-medium text-text-secondary">Trend</span>
          </div>
          <p className="text-xl font-semibold text-text-primary">+18.2%</p>
        </div>
        <div className="bg-white rounded-xl border border-border p-5">
          <div className="flex items-center gap-2 mb-3">
            <Calendar className="w-4 h-4 text-text-secondary" />
            <span className="text-xs font-medium text-text-secondary">Active Days</span>
          </div>
          <p className="text-xl font-semibold text-text-primary">5.2 avg</p>
        </div>
        <div className="bg-white rounded-xl border border-border p-5">
          <div className="flex items-center gap-2 mb-3">
            <Activity className="w-4 h-4 text-text-secondary" />
            <span className="text-xs font-medium text-text-secondary">Intensity</span>
          </div>
          <p className="text-xl font-semibold text-text-primary">High</p>
        </div>
      </div>

      {/* Main Chart Area */}
      <div className="bg-white rounded-xl border border-border p-8">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className="text-sm font-semibold text-text-primary">Activity Over Time</h3>
            <p className="text-xs text-text-secondary">Hourly distribution</p>
          </div>
        </div>

        {/* Simple Bar Chart Visualization */}
        <div className="h-64 flex items-end justify-between gap-2 px-4">
          {timeSlots.map((slot, index) => (
            <div key={index} className="flex-1 flex flex-col items-center gap-2">
              <div
                className="w-full bg-gradient-to-t from-accent/80 to-accent/40 rounded-t-md transition-all duration-300 hover:from-accent hover:to-accent/60"
                style={{ height: `${slot.activity}%` }}
              />
              <span className="text-xs text-text-secondary">{slot.time}</span>
            </div>
          ))}
        </div>
      </div>
    </PageContainer>
  );
}
