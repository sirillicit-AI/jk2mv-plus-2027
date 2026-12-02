/* The digit order is the public skin identifier format in the wardrobe PK3. */
static const struct {
	const char *cvar;
	int count;
} wardrobeParts[] = {
	{"ui_outfit_face", 3}, {"ui_outfit_head", 5}, {"ui_outfit_eyes", 3},
	{"ui_outfit_ears", 3}, {"ui_outfit_top", 4}, {"ui_outfit_legs", 5},
	{"ui_outfit_shoes", 4}, {"ui_outfit_accessory", 3}
};

#define WARDROBE_SLOTS 6
#define WARDROBE_MODEL "reborn/w"
#define WARDROBE_PART_COUNT ((int)ARRAY_LEN(wardrobeParts))

static int UI_WardrobeSlot(void)
{
	return (int)Com_Clamp(1, WARDROBE_SLOTS, trap_Cvar_VariableValue("ui_outfit_slot"));
}

static qboolean UI_WardrobeDecode(const char *model)
{
	int i;
	int prefix = sizeof(WARDROBE_MODEL) - 1;

	if (Q_stricmpn(model, WARDROBE_MODEL, prefix) ||
	    (int)strlen(model) != prefix + WARDROBE_PART_COUNT)
		return qfalse;
	for (i = 0; i < WARDROBE_PART_COUNT; ++i)
		if (model[prefix + i] < '0' || model[prefix + i] >= '0' + wardrobeParts[i].count)
			return qfalse;
	for (i = 0; i < WARDROBE_PART_COUNT; ++i)
		trap_Cvar_SetValue(wardrobeParts[i].cvar, model[prefix + i] - '0');
	return qtrue;
}

static void UI_WardrobeRefreshName(void)
{
	char name[64], cvar[40];
	Com_sprintf(cvar, sizeof(cvar), "ui_outfit_name_%d", UI_WardrobeSlot());
	trap_Cvar_VariableStringBuffer(cvar, name, sizeof(name));
	trap_Cvar_Set("ui_outfit_label", *name ? name : va("Outfit %d", UI_WardrobeSlot()));
}

static void UI_WardrobeSkinPath(char *model, int modelSize, char *path, int pathSize)
{
	const int prefix = sizeof(WARDROBE_MODEL) - 1;
	int i;
	Q_strncpyz(model, WARDROBE_MODEL, modelSize);
	for (i = 0; i < WARDROBE_PART_COUNT; ++i)
		model[prefix + i] = '0' + (int)Com_Clamp(0, wardrobeParts[i].count - 1,
			trap_Cvar_VariableValue(wardrobeParts[i].cvar));
	model[prefix + i] = '\0';
	Com_sprintf(path, pathSize, "models/players/reborn/model_%s.skin", model + 7);
}

static void UI_WardrobePreview(const rectDef_t *rect)
{
	char model[MAX_QPATH], path[MAX_QPATH];
	UI_WardrobeSkinPath(model, sizeof(model), path, sizeof(path));
	trap_WardrobePreview(path, rect->x, rect->y, rect->w, rect->h,
		(int)trap_Cvar_VariableValue("ui_outfit_yaw"),
		(int)trap_Cvar_VariableValue("ui_outfit_camera"));
}

static void UI_WardrobeAction(const char *action)
{
	char model[MAX_QPATH], path[MAX_QPATH], key[40], name[64];
	fileHandle_t file;
	int i;

	if (!Q_stricmp(action, "open")) {
		for (i = 0; i < WARDROBE_SLOTS; ++i) {
			trap_Cvar_Register(NULL, va("ui_outfit_saved_%d", i + 1), "", CVAR_ARCHIVE | CVAR_GLOBAL);
			trap_Cvar_Register(NULL, va("ui_outfit_name_%d", i + 1), "", CVAR_ARCHIVE | CVAR_GLOBAL);
		}
		for (i = 0; i < WARDROBE_PART_COUNT; ++i)
			trap_Cvar_Register(NULL, wardrobeParts[i].cvar, "0", CVAR_TEMP);
		trap_Cvar_Register(NULL, "ui_outfit_slot", "1", CVAR_ARCHIVE | CVAR_GLOBAL);
		trap_Cvar_VariableStringBuffer("model", model, sizeof(model));
		if (!UI_WardrobeDecode(model))
			for (i = 0; i < WARDROBE_PART_COUNT; ++i)
				trap_Cvar_SetValue(wardrobeParts[i].cvar, 0);
		UI_WardrobeRefreshName();
		trap_Cvar_Set("ui_outfit_status", "");
		return;
	}
	if (!Q_stricmp(action, "rotateleft") || !Q_stricmp(action, "rotateright")) {
		int yaw = (int)trap_Cvar_VariableValue("ui_outfit_yaw");
		yaw += !Q_stricmp(action, "rotateleft") ? -22 : 22;
		trap_Cvar_SetValue("ui_outfit_yaw", (yaw + 360) % 360);
		return;
	}
	if (!Q_stricmp(action, "slot")) {
		UI_WardrobeRefreshName();
		trap_Cvar_Set("ui_outfit_status", "");
		return;
	}

	Com_sprintf(key, sizeof(key), "ui_outfit_saved_%d", UI_WardrobeSlot());
	if (!Q_stricmp(action, "load")) {
		trap_Cvar_VariableStringBuffer(key, model, sizeof(model));
		if (!UI_WardrobeDecode(model)) {
			trap_Cvar_Set("ui_outfit_status", "This slot is empty.");
			return;
		}
		UI_WardrobeRefreshName();
		trap_Cvar_Set("ui_outfit_status", "Outfit loaded into the editor.");
		return;
	}
	if (Q_stricmp(action, "save") && Q_stricmp(action, "equip"))
		return;

	UI_WardrobeSkinPath(model, sizeof(model), path, sizeof(path));
	trap_FS_FOpenFile("models/players/reborn/wardrobe/core.skin", &file, FS_READ);
	if (!file)
		trap_FS_FOpenFile(path, &file, FS_READ);
	if (!file) {
		trap_Cvar_Set("ui_outfit_status", "Outfit pack unavailable in this session.");
		return;
	}
	trap_FS_FCloseFile(file);

	if (!Q_stricmp(action, "save")) {
		trap_Cvar_Set(key, model);
		trap_Cvar_VariableStringBuffer("ui_outfit_label", name, sizeof(name));
		Com_sprintf(key, sizeof(key), "ui_outfit_name_%d", UI_WardrobeSlot());
		trap_Cvar_Set(key, name);
		trap_Cvar_Set("ui_outfit_status", va("Saved to slot %d.", UI_WardrobeSlot()));
	} else {
		trap_Cvar_Set("model", model);
		trap_Cvar_Set("team_model", model);
		trap_Cvar_Set("ui_outfit_status", "Outfit equipped.");
	}
}
