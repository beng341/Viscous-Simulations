# Liquid-Simulations
A repository dedicated for Liquid Democracy simulations 

## Structure of the code :

A class for the delegation forest F :
- Digraph (NetwrokX package)
- weights 
- method to calculate p_l (dynamcally).
- method to calculate p_l (Monte Carlo).
- Competence initialization : Uniform, or mix of gaussians. 

Next we have the data generator class :

Generates a set of Fs,

PUMPED (F, k) :
@returns
- new p_l.
- The set of edges removed.
- A copy of the modified F.



### Examples of experiments that might be run

 1. On a complete graph with uniformly random voter competencies, what is the probability of a correct outcome with LD and with direct democracy?
    
    - averaged over t trials
    - for some fixed delegation mechanism
    - graphs and competencies get randomly regenerated each trial
 
 2. On a custom graph with normally distributed voter competencies, what is the probability of a correct outcome with LD, direct democracy, and sortition?
 
    - averaged over t trials
    - delegation and sortition mechanisms are fixed across all trials
    - voters exist on a particular graph that is created before the experiment and is used across all experiments
    