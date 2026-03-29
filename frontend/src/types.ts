export type SpatialPoint = {
  x: number;
  y: number;
};

export type Covariance2D = {
  xx: number;
  xy: number;
  yy: number;
};

export type ElectorateCluster = {
  label: string;
  weight: number;
  center: SpatialPoint;
  covariance: Covariance2D;
  color: string;
  note?: string | null;
};

export type Candidate = {
  name: string;
  position: SpatialPoint;
  color: string;
  party?: string | null;
  note?: string | null;
};

export type StudioScenario = {
  name: string;
  description: string;
  dim_names: string[];
  n_voters: number;
  clusters: ElectorateCluster[];
  candidates: Candidate[];
  plot_title?: string | null;
  bounds_note?: string | null;
  version: "v1";
};

