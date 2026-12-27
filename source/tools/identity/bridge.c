/*
 * Narrow interface to the reference InChI library in an isolated WASI reactor.
 * Inputs have no implicit hydrogens, stereo tags, or directional bond markers.
 * Stereo perception must come from actual coordinates. No file/network I/O.
 */
#include <string.h>
#include <stdint.h>
#include "inchi_api.h"

static inchi_Atom atoms[120];
static char identity[64];
static int count;

int append_atom(int e, int e2, double x, double y, double z) {
    if (count >= 120) return 0;
    inchi_Atom *a = &atoms[count++];
    memset(a, 0, sizeof(*a));
    a->elname[0] = (char)e;
    a->elname[1] = (char)e2;
    a->x = x; a->y = y; a->z = z;
    return 1;
}
int append_bond(int i, int j, int type) {
    if (i<0 || j<0 || i==j || i>=count || j>=count || type<1 || type>3) return 0;
    inchi_Atom *a = &atoms[i], *b = &atoms[j];
    if (a->num_bonds>=MAXVAL || b->num_bonds>=MAXVAL) return 0;
    a->neighbor[a->num_bonds] = (AT_NUM)j;
    b->neighbor[b->num_bonds] = (AT_NUM)i;
    a->bond_type[a->num_bonds++] = (S_CHAR)type;
    b->bond_type[b->num_bonds++] = (S_CHAR)type;
    return 1;
}
const char *compute_key(void) {
    inchi_Input input={0};
    inchi_Output output={0};
    input.atom=atoms;
    input.num_atoms=(AT_NUM)count;
    count=0;
    char options[]="";
    input.szOptions=options;
    int status=GetStdINCHI(&input,&output);
    int generated = (status==inchi_Ret_OKAY || status==inchi_Ret_WARNING) && output.szInChI &&
                 GetStdINCHIKeyFromStdINCHI(output.szInChI, identity)==0;
    FreeStdINCHI(&output);
    return generated ? identity : NULL;
}

