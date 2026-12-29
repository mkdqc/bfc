#include <stdint.h>

/* Macros are goated wtf */
/* TODO: If the compiler could read .o files and inline these OMGGGGGGGG */
// Theres probably some other smarter way to do this hmmm
// Well I could compile this to assembly/machine code and just drop it in the binary
// ready for Cringiest comments awards 2027

#include "include/bf.h"

/* Math operations on u8 */

#define GEN_OP_FUNCTION(type, name, op) \
    type                                \
    name##_##type (type a, type b)      \
    {                                   \
        return a op b;                  \
    }

#define BASIC_OPERATIONS(type)     \
    GEN_OP_FUNCTION (type, add, +) \
    GEN_OP_FUNCTION (type, sub, -) \
    GEN_OP_FUNCTION (type, mul, *) \
    GEN_OP_FUNCTION (type, div, /)

BASIC_OPERATIONS (u8)
BASIC_OPERATIONS (u16)
BASIC_OPERATIONS (u32)
BASIC_OPERATIONS (u64)

/* Conversions to/from f32 */

#define GEN_CONVERSION_FUNCTION(from_type, to_type) \
    void                                            \
    from_type##_2##to_type (void *where)            \
    {                                               \
        *(to_type *)where = *(from_type *)where;    \
    }

GEN_CONVERSION_FUNCTION (u8, f)
GEN_CONVERSION_FUNCTION (f, u8)

GEN_CONVERSION_FUNCTION (u16, f)
GEN_CONVERSION_FUNCTION (f, u16)

GEN_CONVERSION_FUNCTION (u32, f)
GEN_CONVERSION_FUNCTION (f, u32)

GEN_CONVERSION_FUNCTION (u64, f)
GEN_CONVERSION_FUNCTION (f, u64)

/* Math operations on floats */
BASIC_OPERATIONS (f)
