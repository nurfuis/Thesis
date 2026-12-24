import random
import json
import sqlite3
from math import exp, sqrt
import uuid # Import uuid module
import os # Import os module for path manipulation
import argparse # Import argparse module

# --- Core Components: Environment and Genetics ---

class ChallengeType:
    SEIDO = "SEIDO"      # Logic
    GENMU = "GENMU"      # Perception
    RYUEN = "RYUEN"      # Creativity
    YGGDRASIL = "YGGDRASIL"  # Wisdom

class Node:
    """Represents a node in the jungle."""
    def __init__(self, id, coherence, challenge_type, connections=None, influence_level=0):
        self.id = id
        self.coherence = coherence
        self.challenge_type = challenge_type
        self.connections = connections if connections is not None else []
        self.influence_level = influence_level # New: Positive for corruption, negative for blessing

    def __repr__(self):
        return f"Node({self.id}, Coh: {self.coherence:.2f}, Type: {self.challenge_type}, Influence: {self.influence_level})"

class Observer:
    """Base class for an observer with a strategy, genetics, and state."""
    def __init__(self, local_id, start_node, genotype, run_id, config, instance_id=None, initial_energy=None, survival_count=0, influence_level=0, mutation_count=0):
        self.local_id = local_id
        self.instance_id = instance_id if instance_id is not None else str(uuid.uuid4())
        self.run_id = run_id
        self.config = config
        self.strategy_name = self.__class__.__name__
        self.current_node = start_node
        self.path = [start_node.id]
        self.path_coherence = [start_node.coherence]
        self.survival_count = survival_count
        self.influence_level = influence_level
        self.mutation_count = mutation_count
        
        self.genotype = genotype
        
        if self.genotype is None:
            self.phenotype = self._generate_default_phenotype()
            self.energy = int(round(self.config.get("no_genetics_settings", {}).get("initial_energy", self.config["defaults"]["initial_energy"])))
        else:
            self.phenotype = self._generate_phenotype()
            if initial_energy is not None:
                self.energy = int(round(initial_energy))
            else:
                self.energy = int(round(self.phenotype.get("initial_energy_phenotype", self.config["defaults"]["initial_energy"])))
        self.initial_energy = self.energy

    def _trigger_mutation(self):
        """Triggers a mutation in the observer's genotype."""
        if self.genotype is None: # No genetics, no mutation
            return

        self.mutation_count += 1
        # print(f"Mutation occurred for Observer {self.local_id} (Instance: {self.instance_id})!")
        # Select a random trait to mutate
        trait_index = random.randrange(len(self.genotype))
        trait_name, current_allele_pair = self.genotype[trait_index]

        # Get possible alleles for this trait
        possible_alleles = self.config["all_possible_traits"][trait_name]["alleles"]

        # Mutate one of the alleles in the pair
        mutated_allele_pair = list(current_allele_pair)
        allele_to_mutate_index = random.randrange(2) # 0 for first allele, 1 for second
        mutated_allele_pair[allele_to_mutate_index] = random.choice(possible_alleles)
        self.genotype[trait_index] = (trait_name, "".join(mutated_allele_pair))

        # Re-generate phenotype after mutation
        self.phenotype = self._generate_phenotype()

    def _apply_mutation(self):
        if self.genotype is None: # No genetics, no mutation
            return

        mutation_rate = self.config["evolution_settings"]["mutation_rate"]
        if random.random() < mutation_rate:
            self._trigger_mutation()

    def _generate_default_phenotype(self):
        """Generates a phenotype with only default values, for no-genetics mode."""
        return {
            "logic_skill": 0, "perception_skill": 0, "creativity_skill": 0, "wisdom_skill": 0,
            "base_accuracy_phenotype": self.config["defaults"]["base_accuracy_phenotype"],
            "skill_scaling_phenotype": self.config["defaults"]["skill_scaling_phenotype"],
            "initial_energy_phenotype": int(round(self.config["defaults"]["initial_energy"])),
            "base_movement_cost_phenotype": self.config["defaults"]["base_movement_cost_phenotype"],
            "skill_multiplier_phenotype": self.config["defaults"]["skill_multiplier_phenotype"],
            "challenge_roll_modifier_phenotype": self.config["defaults"]["challenge_roll_modifier_phenotype"]
        }

    def _generate_phenotype(self):
        """Generates a phenotype based on the observer's genotype."""
        phenotype = self._generate_default_phenotype()
        allele_props = self.config["allele_properties"]
        trait_sums = {trait: 0 for trait in allele_props.keys()}
        trait_counts = {trait: 0 for trait in allele_props.keys()}

        for trait, allele_pair in self.genotype:
            if trait in allele_props:
                upper_val = allele_props[trait]["upper"]
                lower_val = allele_props[trait]["lower"]
                val = sum(upper_val if c.isupper() else lower_val for c in allele_pair)
                trait_sums[trait] += val
                trait_counts[trait] += 1

        for trait in trait_sums:
            if trait_counts[trait] > 0:
                if trait in ["logic", "perception", "creativity", "wisdom"]:
                    phenotype[f"{trait}_skill"] = trait_sums[trait] + random.randint(0, 10)
                else:
                    phenotype[f"{trait}_phenotype"] = trait_sums[trait] / trait_counts[trait]
        return phenotype

    def get_skill_for_challenge(self, challenge_type):
        trait_map = {
            ChallengeType.SEIDO: "logic_skill",
            ChallengeType.GENMU: "perception_skill",
            ChallengeType.RYUEN: "creativity_skill",
            ChallengeType.YGGDRASIL: "wisdom_skill"
        }
        return self.phenotype.get(trait_map.get(challenge_type, ""), 0)

    def perceive_coherence(self, actual_coherence):
        return actual_coherence

    def perceive_challenge(self, actual_challenge_type):
        perception_skill = self.phenotype.get("perception_skill", 0)
        base_accuracy = self.phenotype.get("base_accuracy_phenotype", 0.25)
        skill_scaling = self.phenotype.get("skill_scaling_phenotype", 0.75)
        prob_correct = max(0, min(1, base_accuracy + (perception_skill / 100.0) * skill_scaling))
        if random.random() < prob_correct:
            return actual_challenge_type
        else:
            all_challenge_types = [ChallengeType.SEIDO, ChallengeType.GENMU, ChallengeType.RYUEN, ChallengeType.YGGDRASIL]
            misidentified_types = [t for t in all_challenge_types if t != actual_challenge_type]
            return random.choice(misidentified_types)

    def choose_next_node(self, nodes):
        raise NotImplementedError

    def move(self, node):
        self.current_node = node
        self.path.append(node.id)
        self.path_coherence.append(node.coherence)

    def __repr__(self):
        return f"{self.strategy_name}(L:{self.local_id}, I:{self.instance_id}, E:{self.energy}, Inf:{self.influence_level}, G:{self.genotype})"

# --- Observer Strategies ---

class RandomWalk(Observer):
    def choose_next_node(self, nodes):
        return nodes[random.choice(self.current_node.connections)]

class CoherenceSurvivor(Observer):
    def choose_next_node(self, nodes):
        options = [nodes[i] for i in self.current_node.connections]
        return max(options, key=lambda n: self.perceive_coherence(n.coherence))

class BornRuleSurvivor(Observer):
    def choose_next_node(self, nodes):
        options = [nodes[i] for i in self.current_node.connections]
        perceived_coherences = [self.perceive_coherence(n.coherence) for n in options]
        weights = [c**2 for c in perceived_coherences]
        total_weight = sum(weights)
        if total_weight == 0: return random.choice(options)
        return random.choices(options, weights=weights, k=1)[0]

class DynamicAdapter(Observer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.dynamic_tuning = self.config["dynamic_adapter_tuning"]
        self.mode = self.dynamic_tuning["initial_mode"]

    def choose_next_node(self, nodes):
        options = [nodes[i] for i in self.current_node.connections]
        evaluated_options = []
        for node_option in options:
            perceived_coherence = self.perceive_coherence(node_option.coherence)
            perceived_challenge_type = self.perceive_challenge(node_option.challenge_type)
            skill_for_challenge = self.get_skill_for_challenge(perceived_challenge_type)
            effective_coherence = perceived_coherence * (1 + skill_for_challenge / 100.0)
            evaluated_options.append((effective_coherence, node_option))

        wisdom_skill = self.phenotype.get("wisdom_skill", self.config["defaults"]["wisdom_skill"])
        wisdom_high_threshold = self.dynamic_tuning["wisdom_high_threshold"]
        wisdom_low_threshold = self.dynamic_tuning["wisdom_low_threshold"]
        low_energy_multiplier = self.dynamic_tuning["low_energy_multiplier"]
        high_energy_multiplier = self.dynamic_tuning["high_energy_multiplier"]

        if wisdom_skill > wisdom_high_threshold and self.energy < (self.initial_energy * low_energy_multiplier):
            self.mode = "COHERENCE_SURVIVOR"
        elif wisdom_skill > wisdom_low_threshold and self.energy > (self.initial_energy * high_energy_multiplier):
            self.mode = "BORN_RULE"

        if self.mode == "COHERENCE_SURVIVOR":
            if not evaluated_options or all(ec <= 0 for ec, _ in evaluated_options):
                return random.choice(options)
            return max(evaluated_options, key=lambda x: x[0])[1]
        elif self.mode == "BORN_RULE":
            weights = [ec**2 for ec, _ in evaluated_options]
            total_weight = sum(weights)
            if total_weight == 0: return random.choice(options)
            return random.choices(options, weights=weights, k=1)[0]

class TyrantAdapter(Observer):
    def choose_next_node(self, nodes):
        options = [nodes[i] for i in self.current_node.connections]
        # Prioritizes nodes with the lowest influence (most blessed) to corrupt them.
        return min(options, key=lambda n: n.influence_level)

class PurifierAdapter(Observer):
    def choose_next_node(self, nodes):
        options = [nodes[i] for i in self.current_node.connections]
        # Prioritizes nodes with the highest influence (most corrupted) to cleanse them.
        return max(options, key=lambda n: n.influence_level)

# --- Database Logging ---

class DatabaseLogger:
    def __init__(self, db_name='simulation_log.db'):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(script_dir, db_name)
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()

    def setup(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS observers (
                run_id TEXT NOT NULL,
                instance_id TEXT NOT NULL,
                local_id INTEGER NOT NULL,
                strategy_name TEXT NOT NULL,
                genotype TEXT NOT NULL,
                energy_level REAL,
                survival_count INTEGER DEFAULT 0,
                influence_level INTEGER DEFAULT 0,
                mutation_count INTEGER DEFAULT 0,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (run_id, instance_id)
            )''')
        # Add mutation_count column if it doesn't exist for backward compatibility
        try:
            self.cursor.execute("ALTER TABLE observers ADD COLUMN mutation_count INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass # Column already exists

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS gene_pool (
                gene_trait TEXT NOT NULL,
                allele_pair TEXT NOT NULL
            )''')
        self.conn.commit()

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS round_history (
                run_id TEXT,
                round_number INTEGER,
                instance_id TEXT,
                local_id INTEGER,
                current_node_id INTEGER,
                chosen_node_id INTEGER,
                challenge_type TEXT,
                challenge_rating INTEGER,
                outcome TEXT,
                cost_incurred REAL,
                energy_after_cost REAL,
                PRIMARY KEY (run_id, round_number, instance_id)
            )''')
        self.conn.commit()

    def get_observers_for_run(self, run_id):
        self.cursor.execute("SELECT instance_id, local_id, strategy_name, genotype, energy_level, survival_count, influence_level, mutation_count FROM observers WHERE run_id = ?", (run_id,))
        rows = self.cursor.fetchall()
        return [{'instance_id': r[0], 'local_id': r[1], 'strategy_name': r[2], 'genotype': r[3], 'energy_level': r[4], 'survival_count': r[5], 'influence_level': r[6], 'mutation_count': r[7]} for r in rows]

    def log_initial_observers(self, observers):
        for obs in observers:
            self.cursor.execute("INSERT OR IGNORE INTO observers (run_id, instance_id, local_id, strategy_name, genotype, energy_level, survival_count, influence_level, mutation_count, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)",
                                (obs.run_id, obs.instance_id, obs.local_id, obs.strategy_name, json.dumps(obs.genotype), obs.energy, obs.survival_count, obs.influence_level, obs.mutation_count))
        self.conn.commit()

    def update_observer_state(self, run_id, instance_id, energy_level, survival_count, influence_level, mutation_count, genotype_json=None):
        if genotype_json:
            self.cursor.execute("UPDATE observers SET energy_level = ?, genotype = ?, survival_count = ?, influence_level = ?, mutation_count = ? WHERE run_id = ? AND instance_id = ?",
                                (energy_level, genotype_json, survival_count, influence_level, mutation_count, run_id, instance_id))
        else:
            self.cursor.execute("UPDATE observers SET energy_level = ?, survival_count = ?, influence_level = ?, mutation_count = ? WHERE run_id = ? AND instance_id = ?",
                                (energy_level, survival_count, influence_level, mutation_count, run_id, instance_id))
        self.conn.commit()

    def log_genes_to_pool(self, genes):
        if not genes:
            return
        gene_data = [(trait, allele_pair) for trait, allele_pair in genes]
        self.cursor.executemany("INSERT INTO gene_pool (gene_trait, allele_pair) VALUES (?, ?)", gene_data)
        self.conn.commit()

    def get_gene_pool(self):
        self.cursor.execute("SELECT gene_trait, allele_pair FROM gene_pool")
        return self.cursor.fetchall()

    def log_round(self, run_id, round_num, observer, chosen_node, challenge, outcome, cost):
        self.cursor.execute("INSERT INTO round_history VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                            (run_id, round_num, observer.instance_id, observer.local_id, observer.current_node.id,
                             chosen_node.id, challenge['type'], challenge['rating'],
                             outcome, cost, observer.energy))
        self.conn.commit()

    def get_last_round_number(self, run_id):
        self.cursor.execute("SELECT MAX(round_number) FROM round_history WHERE run_id = ?", (run_id,))
        result = self.cursor.fetchone()[0]
        return result if result is not None else -1

    def get_latest_run_id_with_observers(self):
        self.cursor.execute("SELECT run_id FROM observers ORDER BY timestamp DESC LIMIT 1")
        result = self.cursor.fetchone()
        return result[0] if result else None

    def close(self):
        self.conn.close()

# --- Simulation Engine ---

class DynamicJungleSimulation:
    def __init__(self, config_path, run_id=None, dynamic_coherence=False, db_name='simulation_log.db', no_genetics=False):
        with open(config_path) as f:
            self.config = json.load(f)

        self.num_nodes = self.config['num_nodes']
        self.num_rounds = self.config['num_rounds']
        self.reinforce_factor = self.config['reinforce_factor']
        self.degrade_factor = self.config['degrade_factor']
        self.all_possible_traits = self.config['all_possible_traits']
        self.num_traits_per_observer = self.config['num_traits_per_observer']
        self.dynamic_coherence = dynamic_coherence
        self.no_genetics = no_genetics
        
        self.nodes = self._create_nodes()
        self.run_id = run_id if run_id is not None else str(uuid.uuid4())
        self.db_logger = DatabaseLogger(db_name=db_name)
        self.db_logger.setup()
        self.start_round = self.db_logger.get_last_round_number(self.run_id) + 1

        strategies = [RandomWalk, CoherenceSurvivor, BornRuleSurvivor]
        if not self.no_genetics:
            strategies.append(DynamicAdapter)
            # strategies.append(TyrantAdapter)
            # strategies.append(PurifierAdapter) # Add new strategy
        self.strategy_map = {s.__name__: s for s in strategies}
        
        if self.no_genetics:
            print(f"Starting NO GENETICS simulation. Run ID: {self.run_id}.")
            self.observers = self._create_initial_observers()
            self.db_logger.log_initial_observers(self.observers)
            return

        previous_run_id_for_loading = self.db_logger.get_latest_run_id_with_observers()
        loaded_observers_data = {}
        if previous_run_id_for_loading:
            all_previous_observers = self.db_logger.get_observers_for_run(previous_run_id_for_loading)
            loaded_observers_data = {obs_data['local_id']: obs_data for obs_data in all_previous_observers}

        self.observers = []
        # print(f"Starting simulation for Run ID: {self.run_id}.")
        
        for local_id, strategy_class in enumerate(self.strategy_map.values()):
            obs_data = loaded_observers_data.get(local_id)
            
            if obs_data and obs_data['survival_count'] > 0:
                instance_id = obs_data['instance_id']
                genotype = json.loads(obs_data['genotype'])
                loaded_energy = obs_data['energy_level']
                survival_count = obs_data['survival_count']
                influence_level = obs_data.get('influence_level', 0) # Use .get for safety
                mutation_count = obs_data.get('mutation_count', 0)
                
                energy_degradation_factor = self.config["defaults"].get("energy_degradation_factor", 1.0)
                degraded_surplus_energy = max(0, loaded_energy) * energy_degradation_factor
                initial_energy_for_restored = int(round(self.config["defaults"]["initial_energy"] + degraded_surplus_energy))
                
                obs = self._create_single_observer(strategy_class, local_id, genotype, instance_id=instance_id, initial_energy=initial_energy_for_restored, survival_count=survival_count, influence_level=influence_level, mutation_count=mutation_count)
                self.observers.append(obs)
            else:
                genotype = None if self.no_genetics else self._generate_random_genotype()
                obs = self._create_single_observer(strategy_class, local_id, genotype)
                self.observers.append(obs)
        
        self.db_logger.log_initial_observers(self.observers)

    def _create_nodes(self):
        challenge_type_source = [ChallengeType.SEIDO, ChallengeType.GENMU, ChallengeType.RYUEN, ChallengeType.YGGDRASIL]
        nodes = []
        for i in range(self.num_nodes):
            challenge = None if self.no_genetics else random.choice(challenge_type_source)
            initial_influence = random.randint(self.config["node_generation"]["initial_influence_min"], self.config["node_generation"]["initial_influence_max"])
            nodes.append(Node(id=i, coherence=random.random(), challenge_type=challenge, influence_level=initial_influence))

        min_connections = self.config["node_generation"]["min_connections"]
        max_connections = self.config["node_generation"]["max_connections"]
        for node in nodes:
            num_connections = random.randint(min_connections, max_connections)
            possible_connections = [n.id for n in nodes if n.id != node.id]
            node.connections = random.sample(possible_connections, num_connections)
        return {node.id: node for node in nodes}

    def _generate_random_genotype(self):
        gene_pool = self.db_logger.get_gene_pool()
        gene_pool_draw_probability = self.config.get("legacy_settings", {}).get("gene_pool_draw_probability", 0.0)

        all_possible_trait_names = list(self.all_possible_traits.keys())
        trait_weights = [self.all_possible_traits[trait]["weight"] for trait in all_possible_trait_names]
        selected_traits = random.choices(all_possible_trait_names, weights=trait_weights, k=self.num_traits_per_observer)
        
        genotype_list = []
        for trait in selected_traits:
            if gene_pool and random.random() < gene_pool_draw_probability:
                # Draw from the gene pool
                trait_specific_pool = [gene for gene in gene_pool if gene[0] == trait]
                if trait_specific_pool:
                    _, allele_pair = random.choice(trait_specific_pool)
                    genotype_list.append((trait, allele_pair))
                else:
                    # Fallback to default generation if no matching trait in pool
                    alleles = self.all_possible_traits[trait]["alleles"]
                    allele_pair = random.choice(alleles) + random.choice(alleles)
                    genotype_list.append((trait, allele_pair))
            else:
                # Default generation
                alleles = self.all_possible_traits[trait]["alleles"]
                allele_pair = random.choice(alleles) + random.choice(alleles)
                genotype_list.append((trait, allele_pair))
        return genotype_list

    def _create_single_observer(self, strategy_class, local_id, genotype, instance_id=None, initial_energy=None, survival_count=0, influence_level=0, mutation_count=0):
        start_node = self.nodes[0]
        return strategy_class(
            local_id=local_id, start_node=start_node, genotype=genotype, run_id=self.run_id,
            config=self.config, instance_id=instance_id, initial_energy=initial_energy,
            survival_count=survival_count, influence_level=influence_level, mutation_count=mutation_count
        )

    def _create_initial_observers(self):
        observers = []
        for i, strategy_class in enumerate(self.strategy_map.values()):
            genotype = None if self.no_genetics else self._generate_random_genotype()
            obs = self._create_single_observer(strategy_class, i, genotype, instance_id=str(uuid.uuid4()))
            observers.append(obs)
        return observers

    def run(self):
        end_round = self.start_round + self.num_rounds
        # print(f"Starting Simulation Run ID: {self.run_id}, running rounds {self.start_round} to {end_round-1}")

        for i in range(self.start_round, end_round):
            random.shuffle(self.observers)
            for observer in self.observers:
                if observer.energy <= 0: continue

                chosen_node = observer.choose_next_node(self.nodes)

                # --- Coherence-based Mutation ---
                if not self.no_genetics:
                    coherence_mutation_settings = self.config.get("coherence_mutation_settings", {})
                    if coherence_mutation_settings.get("enabled", False):
                        mutation_chance_multiplier = coherence_mutation_settings.get("mutation_chance_multiplier", 0.0)
                        mutation_probability = (1.0 - chosen_node.coherence) * mutation_chance_multiplier
                        if random.random() < mutation_probability:
                            observer._trigger_mutation()

                # --- Influence Application ---
                if observer.strategy_name == 'TyrantAdapter':
                    amount = self.config["tyrant_settings"]["influence_application_amount"]
                    chosen_node.influence_level += amount
                elif observer.strategy_name == 'PurifierAdapter':
                    amount = self.config["purifier_settings"]["influence_application_amount"]
                    chosen_node.influence_level += amount

                # --- Challenge & Cost Calculation ---
                if self.no_genetics:
                    final_cost = self.config["defaults"]["base_movement_cost_phenotype"]
                    outcome = "Traversal"
                    challenge = {'type': 'None', 'rating': 0}
                else:
                    challenge = {'type': chosen_node.challenge_type, 'rating': random.randint(self.config["challenge_settings"]["min_rating"], self.config["challenge_settings"]["max_rating"])}
                    
                    skill = observer.get_skill_for_challenge(challenge['type'])
                    
                    skill_multiplier = observer.phenotype.get("skill_multiplier_phenotype", self.config["defaults"]["skill_multiplier_phenotype"])
                    
                    roll_modifier = observer.phenotype.get("challenge_roll_modifier_phenotype", self.config["defaults"]["challenge_roll_modifier_phenotype"])
                    
                    roll = random.randint(1, 20) + roll_modifier
                    
                    outcome = "Success" if (skill * skill_multiplier) + roll > challenge['rating'] else "Failure"
                    
                    base_cost = observer.phenotype.get("base_movement_cost_phenotype", self.config["defaults"]["base_movement_cost_phenotype"])
                    
                    cost_multiplier = self.config["movement_costs"]["success_multiplier"] if outcome == "Success" else self.config["movement_costs"]["failure_multiplier"]
                    
                    final_cost = int(round(base_cost * cost_multiplier))
                
                # Apply Metabolic Load
                metabolic_load_factor = self.config.get("legacy_settings", {}).get("metabolic_load_factor", 0.0)
                final_cost += int(round(observer.mutation_count * metabolic_load_factor))

                observer.energy -= final_cost

                # --- Node Interaction Effects ---
                # Energy drain on corrupted nodes
                if chosen_node.influence_level > 0 and observer.strategy_name not in ['TyrantAdapter', 'PurifierAdapter']:
                    stolen_energy_percentage = self.config["tyrant_settings"].get("energy_steal_percentage", 0.0)
                    stolen_amount = int(round(observer.energy * stolen_energy_percentage))
                    observer.energy = max(0, observer.energy - stolen_amount)
                    outcome = "Drained"

                # Energy dividend on blessed nodes
                if chosen_node.influence_level < 0 and observer.influence_level < 0:
                    dividend_per_level = self.config["purifier_settings"].get("merit_energy_dividend_per_level", 0.0)
                    energy_gain = int(round(abs(observer.influence_level) * dividend_per_level))
                    observer.energy += energy_gain
                    outcome = "Blessed"

                # Nudge observer's influence towards the node's influence
                if observer.strategy_name not in ['TyrantAdapter', 'PurifierAdapter']:
                    nudge_factor = 1 # Could be moved to config
                    observer.influence_level += int(round(chosen_node.influence_level * nudge_factor))

                # nudge_factor = 1 # Could be moved to config
                # observer.influence_level += int(round(chosen_node.influence_level * nudge_factor))

                self.db_logger.log_round(self.run_id, i, observer, chosen_node, challenge, outcome, final_cost)
                observer.move(chosen_node)

                if self.dynamic_coherence:
                    if observer.strategy_name == 'RandomWalk':
                        chosen_node.coherence = max(0.01, chosen_node.coherence - self.degrade_factor)
                    else:
                        chosen_node.coherence = min(1.0, chosen_node.coherence + self.reinforce_factor)

            # --- End of Round Updates ---
            for observer in self.observers:
                observer._apply_mutation() # Apply mutation at the end of each round
                # Tyrants and Purifiers gain influence over time
                if observer.strategy_name == 'TyrantAdapter' and observer.influence_level < 500:
                    observer.influence_level += 1
                elif observer.strategy_name == 'PurifierAdapter' and observer.influence_level > -500:
                    observer.influence_level -= 1
               
                # Apply costs based on influence level
                if observer.influence_level < 0:
                    # Pay a maintenance cost for purity
                    maintenance_cost_per_level = self.config["purifier_settings"].get("purity_maintenance_cost_per_level", 0.0)
                    observer.energy -= int(round(abs(observer.influence_level) * maintenance_cost_per_level))
                
                elif observer.influence_level > 0:
                    # Apply costs for corruption
                    cost_per_level = self.config["tyrant_settings"].get("corruption_cost_per_level", 0.0)
                    observer.energy -= int(round(observer.influence_level * cost_per_level))
                    
            # --- Check Observer States ---
            if (i + 1) % self.config["logging_settings"]["round_print_frequency"] == 0:
                print(f"--- Round {i+1} Status Update ---")
                for obs in self.observers:
                    print(f"  {obs.strategy_name}(L:{obs.local_id}) E: {obs.energy}, Inf: {obs.influence_level}, Surv: {obs.survival_count}")

        # --- End of Simulation ---
        for observer in self.observers:
            if observer.energy > 0:
                observer.survival_count += 1
            else:
                retirement_threshold = self.config.get("legacy_settings", {}).get("retirement_threshold", 10)
                if observer.mutation_count >= retirement_threshold:
                    self.db_logger.log_genes_to_pool(observer.genotype)
                observer.survival_count = 0
            self.db_logger.update_observer_state(self.run_id, observer.instance_id, observer.energy, observer.survival_count, observer.influence_level, observer.mutation_count, json.dumps(observer.genotype))
        
        self.db_logger.close()
        # print(f"Log data saved to {self.db_logger.db_path} for Run ID: {self.run_id}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Run a dynamic jungle simulation.')
    parser.add_argument('--dynamic-coherence', action='store_true', help='Enable dynamic coherence updates.')
    parser.add_argument('--run-id', type=str, help='Specify a run ID for the simulation.')
    parser.add_argument('--db-name', type=str, default='simulation_log.db', help='Name of the database file to use.')
    parser.add_argument('--no-genetics', action='store_true', help='Run simulation without genetics and challenges.')
    parser.add_argument('--config', type=str, default='config/simulation_config.json', help='Path to the configuration file.')
    args = parser.parse_args()

    config_path = args.config 
    sim = DynamicJungleSimulation(
        config_path=config_path, 
        run_id=args.run_id, 
        dynamic_coherence=args.dynamic_coherence,
        db_name=args.db_name,
        no_genetics=args.no_genetics
    )
    sim.run()