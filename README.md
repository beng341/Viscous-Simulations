# Liquid-Simulations
A repository dedicated for Liquid Democracy simulations 

## Structure oof the code :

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