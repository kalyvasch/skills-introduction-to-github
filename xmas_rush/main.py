import engine;
from  .character.client  import *;
from  .globals           import *;

def main():
   global active;
   global root_actor;
   global window;
   global renderer;

   engine.init();

   window   = engine.window_t("Xmas Rush");
   renderer = engine.renderer_t(window);

   engine.reg_workdir("assets/");
   engine.reg_inputmap(".inputmap", window);
   engine.reg_maxfps(60);

   engine.load_scene("lvls/testing.lvl");

   t = engine.sprite3d_t(engine.glm.vec3(0, 0, 0), "chars/guy.anim");
   t.play("dance");

   while window.is_alive():
      engine.delta();
      renderer.render();
      engine.poll_events();

      if engine.key_just_pressed("esc"):
         window.toggle_mouse_capture();
      #--

      engine.cpu_relief();
   #--

   engine.die();
   return;
#--

if __name__ == "__main__":
   main();
#--

#                                       The Symbol Of Faith
#   I believe in one God, the Father Almighty, Maker of Heaven and Earth and of all things visible and invisible.
#   And in one Lord Jesus Christ, the Son of God, the only-begotten, begotten of the Father before all ages.
#   Light of light; true God of true God; begotten, not made; of one essence with the Father; by Whom all things were made;
#   Who for us men and for our salvation came down from Heaven, and was incarnate of the Holy Spirit and the Virgin Mary, and became man.
#   And He was crucified for us under Pontius Pilate, and suffered, and was buried.
#   And the third day He arose again, according to the Scriptures, and ascended into Heaven, and sits at the right hand of the Father;
#   And He shall come again with glory to judge the living and the dead; Whose Kingdom shall have no end.
#   And in the Holy Spirit, the Lord, the Giver of Life, Who proceeds from the Father; Who with the Father and the Son together is worshipped and glorified; Who spoke by the prophets.
#   In one Holy, Catholic, and Apostolic Church.
#   I acknowledge one baptism for the remission of sins.
#   I look for the resurrection of the dead and the life of the world to come.
#                                             Amen.
