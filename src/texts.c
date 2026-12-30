/* Xenoblade Chronicles 3D (EUR) - the mod's own texts, in the language of the game: new rows of MNU_shop, a table that is always
   loaded. They are written in texts.py; build_data.py puts them into the files. */
const char *table_text(const char *table, const char *column, int row);

const char *mod_text(int row)
{
    return table_text("MNU_shop", "name", row);
}
