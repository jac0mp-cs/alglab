"""
Docstring for Representative-based ILP Formulation
"""
import networkx as nx
import gurobipy as gp
from gurobipy import GRB
import test_model as tm

class REP_GUROBI:
    def __init__(self, G: nx.Graph, num_colors: int = None):
        self.graph = G
        self.vertices = list(G.nodes())
        self.edges = list(G.edges())

        if num_colors is None:
            max_degree = max([val for (_,val) in G.degree()])
            num_colors = max_degree + 1
        
        self.colors = range(num_colors)

        self.model = gp.Model("GraphColoring")
        self.model.setParam('OutputFlag', 0)

        self.x = {}

        self._create_variables()
        self._create_constraints()
        self._create_objective()

    def _create_variables(self):
        for v in self.vertices:
            for w in self.vertices:
                if w not in self.graph.neighbors(v) and w <= v:
                    self.x[v,w] = self.model.addVar(vtype=GRB.BINARY, name=f"x_{v}_{w}")
    
    def _create_objective(self):
        self.model.setObjective(gp.quicksum(self.x[v,v] for v in self.vertices), GRB.MINIMIZE)

    def _create_constraints(self):
        # every vertex chooses exactly one representative w
        for v in self.vertices:
            self.model.addConstr(gp.quicksum(self.x[k,w] for k,w in self.x.keys() if k==v) == 1)

        # adjacent vertices don't share the same rep + marked representative must be representative
        for u,v in self.graph.edges(): 
            for w in self.vertices:
                if (u,w) in self.x and (v,w) in self.x:
                    self.model.addConstr(self.x[u,w] + self.x[v,w] <= self.x[w,w])

        # before hand in I have to understand why this is necessay more thoroughly 
        for (v, w) in self.x:
            if v != w:
             self.model.addConstr(self.x[v,w] <= self.x[w,w])

    def solve(self, G: nx.Graph, time_limit : float = None):
        if time_limit:
            self.model.setParam('TimeLimit', time_limit)

        self.model.optimize()

        if self.model.Status in (GRB.OPTIMAL, GRB.TIME_LIMIT):
            if self.model.SolCount == 0:
                return None
            coloring = {}
            rep_to_color = {}
            color_counter = 0

            for v in self.vertices:
                for w in self.vertices:
                    if (v,w) in self.x and self.x[v,w].X > 0.5:
                        if w not in rep_to_color:
                            rep_to_color[w] = color_counter
                            color_counter += 1
                        coloring[v] = rep_to_color[w]
                        break
            return coloring
        return None


if __name__ == "__main__":
    def REP_GUROBI_Wrapper(G: nx.Graph) -> tuple[dict[int,int],int]:
        solver = REP_GUROBI(G)
        coloring = solver.solve(G)
        if coloring is None:
            raise Exception("coloring is None")
        num_colors = len(set(coloring.values()))
        return coloring, num_colors
    tm.test_model(REP_GUROBI_Wrapper)

