import networkx as nx
import test_model as tp
from ortools.sat.python import cp_model
from ortools.sat.python.cp_model import IntVar
import test_model as tm

class CP_UNEQ:
    def __init__(self, G: nx.Graph, num_colors: int = None):
        self.graph = G
        self.vertices = list(G.nodes())
        self.edges = list(G.edges())
        self.model = cp_model.CpModel()
        self.z : dict[int,IntVar]= {}
        self.z_max = None

        if num_colors is None:
            max_degree = max(val for _,val in G.degree())
            num_colors = max_degree + 1

        self.colors = range(num_colors) 
        self.num_colors = num_colors - 1

        self._add_variables()
        self._add_constraints()
        self._add_objective()

    def _add_variables(self):
        for v in self.vertices:
            self.z[v] = self.model.new_int_var(0, self.num_colors, f"{v}")
        self.z_max = self.model.NewIntVar(0, self.num_colors, f"z_max")

    def _add_constraints(self):
        for u,v in self.edges:
            self.model.Add(self.z[u] != self.z[v])
        
        for v in self.vertices:
            self.model.Add(self.z[v] <= self.z_max)

    def _add_objective(self):
        self.model.Minimize(self.z_max)


    def solve(self, time_limit: float = None):
        solver = cp_model.CpSolver()
        
        if time_limit:
            solver.parameters.max_time_in_seconds = time_limit
        status = solver.Solve(self.model)

        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            coloring = {v: solver.Value(self.z[v] ) for v in self.vertices}
            return coloring
        return None

if __name__ == "__main__":
    G = nx.kneser_graph(5,2)
    model = CP_UNEQ(G)

    model.solve()
    def CPSAT_Wrapper(G: nx.Graph) -> tuple[dict[int,int], int]:
        solver = CP_UNEQ(G)
        coloring = solver.solve()
        if coloring is None:
            raise Exception("No solution found")
        num_colors = len(set(coloring.values()))
        return coloring, num_colors
    tm.test_model(CPSAT_Wrapper)



    


