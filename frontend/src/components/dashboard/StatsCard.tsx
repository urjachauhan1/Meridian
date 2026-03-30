/**
 * A compact statistics card for the dashboard overview row.
 *
 * @param title - Card label
 * @param value - Primary metric value
 * @param icon - Lucide icon component
 * @param description - Secondary descriptor below the value
 * @param accent - Whether to highlight in primary color (for urgent items)
 */

import { type LucideIcon } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { cn } from "@/lib/utils";

interface StatsCardProps {
  title: string;
  value: string;
  icon: LucideIcon;
  description?: string;
  accent?: boolean;
}

export function StatsCard({ title, value, icon: Icon, description, accent }: StatsCardProps) {
  return (
    <Card className="p-4">
      <CardContent className="p-0 space-y-3">
        <div className="flex items-center justify-between">
          <p className="text-xs text-muted-foreground font-medium uppercase tracking-wide">
            {title}
          </p>
          <Icon className={cn("h-4 w-4", accent ? "text-primary" : "text-muted-foreground")} />
        </div>
        <div>
          <p className={cn("text-2xl font-semibold tracking-tight", accent && "text-primary")}>
            {value}
          </p>
          {description && (
            <p className="text-xs text-muted-foreground mt-0.5">{description}</p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
