import math

x = 0.1 / 2.0
a_p = math.exp(-x)
var_p = 1.0 / (1.0 - a_p ** 2)
# candidate origin of spec's 1.0508: sim sum h^2 approximated by 1/(2x), i.e. 1-d^2 ~ 2x
print("2x/(1-exp(-2x))", (2 * x) / (1.0 - math.exp(-2 * x)))
print("var_p / (1/(2x))", var_p * (2 * x))
print("exact 1-d^2 = 2x - x^2 =", 2 * x - x * x)
print("spec 1.0508 minus exact squared DC 1.0510521", 1.0508 - 1.0510521089384168)
print("spec 1.0508 minus candidate 1.0508336", 1.0508 - (2 * x) / (1.0 - math.exp(-2 * x)))
